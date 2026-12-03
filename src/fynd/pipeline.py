"""Finding project ideas: search for papers, pull out what the authors say is
missing, then write and score an idea for each one.
"""

import dataclasses
import datetime
import uuid

import psycopg
from psycopg.types.json import Jsonb

from fynd.adapters import Adapters, ModelCost

# How far back a search looks. A student needs a project nobody has finished
# yet, and a gap stated ten years ago has usually been filled since.
SEARCH_YEARS = 5

# How long a paper nobody could read waits before another try. A retry is one
# free request, so there is no need to give up on it.
RETRY_AFTER_DAYS = 90

# The outcomes that never change, so a later run skips the paper for good.
SETTLED_OUTCOMES = ("used", "no_gap", "too_old", "title_mismatch")


@dataclasses.dataclass
class RunSummary:
    """What one run did, for the person or the page that started it."""

    run_id: str
    problem_domain: str
    status: str
    step_counts: dict[str, int]
    proposal_ids: list[str]


def new_id() -> str:
    """Make an id for a new row.

    Returns:
        A random id. Ids are random rather than counted, so the number of rows
        Fynd holds stays private.
    """
    return uuid.uuid4().hex


def start_run(bookkeeping: psycopg.Connection, problem_domain: str) -> str:
    """Record that a run started, before the run does anything else.

    Args:
        bookkeeping: The connection that commits on its own, so the record
            outlives the work it describes.
        problem_domain: The field the run searches in.

    Returns:
        The id of the new run. Every later write carries it.
    """
    run_id = new_id()
    bookkeeping.execute(
        "INSERT INTO discovery_runs (id, problem_domain, status) "
        "VALUES (%s, %s, 'running')",
        (run_id, problem_domain),
    )
    return run_id


def finish_run(
    bookkeeping: psycopg.Connection,
    run_id: str,
    status: str,
    step_counts: dict[str, int],
    failure_reason: str | None,
) -> None:
    """Record how a run ended.

    Args:
        bookkeeping: The connection that commits on its own, so the record of
            a failed run survives the rollback of the work.
        run_id: The run to close.
        status: Either "finished" or "failed".
        step_counts: How many rows each step wrote, which says how far a failed
            run got.
        failure_reason: The text of the error, or None for a run that finished.
    """
    # WHERE finished_at IS NULL, so a second call cannot move the finish time.
    bookkeeping.execute(
        """
        UPDATE discovery_runs
        SET finished_at = now(), status = %s, step_counts = %s, failure_reason = %s
        WHERE id = %s AND finished_at IS NULL
        """,
        (status, Jsonb(step_counts), failure_reason, run_id),
    )


def record_cost(
    bookkeeping: psycopg.Connection, run_id: str, step: str, cost: ModelCost
) -> None:
    """Write the model_calls row for one paid call.

    The pipeline owns this table, because an adapter has no database and only
    reports what its call cost. Four of the nine steps pay for a call, so the
    insert sits in one place rather than in four.

    The row goes on the bookkeeping connection. The call was paid for whatever
    happens next, and the ten pound monthly cap is counted from these rows, so
    a row rolled back with the work would hide real money.

    Args:
        bookkeeping: The connection that commits on its own.
        run_id: The run the call belongs to.
        step: The step that made the call, for example "judge".
        cost: What the call cost.
    """
    bookkeeping.execute(
        """
        INSERT INTO model_calls (
            id, discovery_run_id, step, model, tokens_in, tokens_out,
            cost_gbp, duration_ms
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            new_id(),
            run_id,
            step,
            cost.model,
            cost.tokens_in,
            cost.tokens_out,
            cost.cost_gbp,
            cost.duration_ms,
        ),
    )


def discover(problem_domain: str, adapters: Adapters) -> RunSummary:
    """Run one discovery for one problem domain.

    Args:
        problem_domain: The field to search in. It must already be a row in
            problem_domains.
        adapters: Everything outside Fynd this run touches, and the database
            connection it writes through.

    Returns:
        A summary of the run, with the id of every proposal it wrote.

    Raises:
        Exception: Whatever a step raised, unchanged, once the run row records
            the failure. The row and the caller then never disagree about what
            happened.
    """
    connection = adapters.connection
    bookkeeping = adapters.bookkeeping
    step_counts = {"papers": 0, "skipped": 0, "quotes": 0, "proposals": 0}
    proposal_ids: list[str] = []
    now = datetime.datetime.now(datetime.UTC)

    run_id = start_run(bookkeeping, problem_domain)
    try:
        # 1. Search for papers. The search words come out of the database, so a
        #    query that stops paying off can be switched off with no code
        #    change. A paper already in the catalog keeps its stored outcome,
        #    which is what stops this run repeating work an earlier one did.
        fresh_papers = []
        skipped = 0
        with connection.transaction():
            queries = connection.execute(
                "SELECT query FROM domain_queries "
                "WHERE problem_domain = %s AND is_active ORDER BY query",
                (problem_domain,),
            ).fetchall()
            for (query,) in queries:
                for found in adapters.papers.search(
                    query, since_year=now.year - SEARCH_YEARS
                ):
                    connection.execute(
                        """
                        INSERT INTO papers (id, source_id, title, authors, year, url)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (source_id) DO NOTHING
                        """,
                        (
                            new_id(),
                            found.source_id,
                            found.title,
                            list(found.authors),
                            found.year,
                            found.url,
                        ),
                    )
                    paper_id, outcome, retry_after = connection.execute(
                        "SELECT id, outcome, retry_after FROM papers "
                        "WHERE source_id = %s",
                        (found.source_id,),
                    ).fetchone()
                    if outcome in SETTLED_OUTCOMES:
                        skipped += 1
                        continue
                    if retry_after is not None and retry_after > now:
                        # Unreadable or a dead link, and the retry date has not
                        # come round yet.
                        skipped += 1
                        continue
                    fresh_papers.append((paper_id, found))
        # Counted after the savepoint and not inside it, so a step that rolls
        # back cannot leave a count of rows that are no longer there.
        step_counts["papers"] = len(fresh_papers)
        step_counts["skipped"] = skipped

        # 2. Read the full text. A paper nobody can read says so in its own
        #    row, with a date for the next free try, and goes no further.
        readable = []
        for paper_id, paper in fresh_papers:
            with connection.transaction():
                full_text = adapters.full_text.fetch(paper)
                if full_text is None:
                    connection.execute(
                        "UPDATE papers SET outcome = 'unreadable', "
                        "retry_after = now() + %s WHERE id = %s",
                        (datetime.timedelta(days=RETRY_AFTER_DAYS), paper_id),
                    )
                    continue
                connection.execute(
                    "UPDATE papers SET full_text_source = %s WHERE id = %s",
                    (paper.url, paper_id),
                )
                readable.append((paper_id, full_text))

        # 3. Pull the gap sentences out of each paper. Each one is stored word
        #    for word with no plain summary yet, because a summary is paid work
        #    and the free checks below may still throw the quote away.
        gaps = []
        for paper_id, full_text in readable:
            stored = []
            with connection.transaction():
                found_gaps, cost = adapters.models.find_gap_sentences(full_text)
                record_cost(bookkeeping, run_id, "find_gap_sentences", cost)
                for gap in found_gaps:
                    quote_id = new_id()
                    connection.execute(
                        "INSERT INTO quotes (id, paper_id, sentence, paper_section, "
                        "discovery_run_id) VALUES (%s, %s, %s, %s, %s)",
                        (quote_id, paper_id, gap.sentence, gap.paper_section, run_id),
                    )
                    stored.append((quote_id, paper_id, gap))
            gaps.extend(stored)
            step_counts["quotes"] += len(stored)

        # 4. Run the four free checks on the date, the quote, the title and the
        #    link, and drop what fails. Issue 8 owns them. They sit here, ahead
        #    of every paid step, so no model is paid to write about a quote a
        #    free check is about to throw away.

        # 5. Merge the gaps that say the same thing. Issue 9 owns it.

        # Steps 6 to 9 run once per gap, because one gap becomes one proposal.
        for quote_id, paper_id, gap in gaps:
            # 6. Find what already exists. This runs before the proposal is
            #    written, because "how it differs" cannot be written before you
            #    know what it differs from. The rows wait for step 9, which is
            #    where the proposal they hang off is inserted.
            solutions = adapters.solutions.search(gap)

            # 7. Write the proposal, and say its quote again in plain words.
            with connection.transaction():
                draft, cost = adapters.models.write_proposal(gap, solutions)
                record_cost(bookkeeping, run_id, "write_proposal", cost)
                summary, cost = adapters.models.plain_summary(gap.sentence)
                record_cost(bookkeeping, run_id, "plain_summary", cost)
                connection.execute(
                    "UPDATE quotes SET plain_summary = %s WHERE id = %s",
                    (summary, quote_id),
                )

            # 8. Score the proposal, so step 9 can store the score with it.
            with connection.transaction():
                score, cost = adapters.models.judge(draft)
                record_cost(bookkeeping, run_id, "judge", cost)

            # 9. Route it. The proposal row is written once and complete, with
            #    its score already in it, and is left queued, which means no
            #    published date and no reject reason. The owner reviews the
            #    first twenty by hand.
            with connection.transaction():
                proposal_id = new_id()
                connection.execute(
                    """
                    INSERT INTO proposals (
                        id, title, problem, how_it_differs, getting_started,
                        problem_domain, research_domain, judge_score,
                        discovery_run_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        proposal_id,
                        draft.title,
                        draft.problem,
                        draft.how_it_differs,
                        draft.getting_started,
                        problem_domain,
                        draft.research_domain,
                        score,
                        run_id,
                    ),
                )
                connection.execute(
                    "INSERT INTO proposal_quotes (proposal_id, quote_id) "
                    "VALUES (%s, %s)",
                    (proposal_id, quote_id),
                )
                for solution in solutions:
                    connection.execute(
                        "INSERT INTO existing_solutions (id, proposal_id, name, "
                        "url, kind) VALUES (%s, %s, %s, %s, %s)",
                        (
                            new_id(),
                            proposal_id,
                            solution.name,
                            solution.url,
                            solution.kind,
                        ),
                    )
                # The paper paid off, so a later run leaves it alone.
                connection.execute(
                    "UPDATE papers SET outcome = 'used' WHERE id = %s", (paper_id,)
                )
            proposal_ids.append(proposal_id)
            step_counts["proposals"] += 1
    except Exception as error:
        # The record goes on its own connection, so it survives the rollback
        # that throws the work away. Every step also wrote inside its own
        # savepoint, which keeps the work transaction usable, so a step that
        # failed on the database does not stop the steps after it.
        finish_run(bookkeeping, run_id, "failed", step_counts, str(error))
        raise

    finish_run(bookkeeping, run_id, "finished", step_counts, None)
    return RunSummary(
        run_id=run_id,
        problem_domain=problem_domain,
        status="finished",
        step_counts=step_counts,
        proposal_ids=proposal_ids,
    )
