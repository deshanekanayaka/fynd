"""Finding project ideas: search for papers, pull out what the authors say is
missing, then write and score an idea for each one.
"""

import dataclasses
import datetime
import uuid

import psycopg
from psycopg.types.json import Jsonb

from fynd.adapters import Adapters, ModelCost

# How far back the first search for a domain looks. A student needs a project
# nobody has finished yet, and a gap stated ten years ago has usually been
# filled since. Every later run starts from the last run that finished.
SEARCH_YEARS = 5

# The two stops of the 6 December decision. The first one to fire wins.
#
# PROPOSAL_LIMIT is the goal, and it is the launch sample size, so a healthy
# run ends when it has produced what it came for. PAPER_LIMIT is the safety
# net, and it catches a query that reads papers and yields nothing. The net
# counts papers the run could read, not papers it found, because one paper in
# five has no readable full text.
PROPOSAL_LIMIT = 4
PAPER_LIMIT = 20

# How many papers a run tries to read before it gives up. One paper in five
# has no readable full text, so twice the paper limit leaves room for the
# normal failure rate and still stops a run on the day every fetch fails.
FETCH_LIMIT = PAPER_LIMIT * 2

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


def search_since(
    bookkeeping: psycopg.Connection,
    problem_domain: str,
    now: datetime.datetime,
) -> int:
    """Work out the earliest year this run asks for.

    The window starts at the last run that finished, so a second run for the
    same domain reads what has been published since the first one, and pays
    nothing to look at papers it has already seen. A failed run does not move
    the window, because the papers it found were thrown away with its work.

    Args:
        bookkeeping: The connection the run records ride on.
        problem_domain: The field this run searches in.
        now: The moment the run started.

    Returns:
        The year to search from. For the first run in a domain that is five
        years back.
    """
    # A run that hit one of its two stops left papers it never read, and
    # moving the window past them would put those years out of reach for
    # good. Only a run that finished everything it found moves the window.
    (last_finished,) = bookkeeping.execute(
        """
        SELECT max(started_at) FROM discovery_runs
        WHERE problem_domain = %s AND status = 'finished'
          AND coalesce(step_counts ->> 'capped', '0') = '0'
        """,
        (problem_domain,),
    ).fetchone()
    if last_finished is None:
        return now.year - SEARCH_YEARS
    return last_finished.year


def record_step(
    bookkeeping: psycopg.Connection,
    run_id: str,
    step: str,
    started_at: datetime.datetime,
    outcome: str,
    query: str | None = None,
    detail: dict | None = None,
) -> None:
    """Write the run_steps row for one step that just ended.

    The row goes on the bookkeeping connection, like every other record of a
    run, so the story of a run that died is still there to read.

    Args:
        bookkeeping: The connection that commits on its own.
        run_id: The run the step belongs to.
        step: The name of the step, for example "search".
        started_at: When the step started.
        outcome: What happened, in one word.
        query: The search phrase the step ran, or None.
        detail: The numbers the replay of issue 27 shows.
    """
    # Both times come from the same clock, which is this one. Postgres now()
    # is the moment the transaction opened and not the moment of the write, so
    # a run whose records ride inside one transaction would store an end time
    # earlier than the start time it was handed.
    bookkeeping.execute(
        """
        INSERT INTO run_steps (
            id, discovery_run_id, step, query, outcome, started_at, ended_at, detail
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            new_id(),
            run_id,
            step,
            query,
            outcome,
            started_at,
            datetime.datetime.now(datetime.UTC),
            Jsonb(detail or {}),
        ),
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
    # "capped" says a stop fired, which is what keeps search_since from moving
    # the window past papers this run never read.
    step_counts = {"papers": 0, "skipped": 0, "quotes": 0, "proposals": 0, "capped": 0}
    proposal_ids: list[str] = []
    now = datetime.datetime.now(datetime.UTC)

    # What the run is doing right now, so the step that raises still leaves a
    # row for the replay to show. Without it the story stops one step early,
    # exactly where the reader most needs it.
    in_progress: list = [None, None, None]

    def begin(step: str, query: str | None = None) -> datetime.datetime:
        """Mark a step as started, and hand back the time it started."""
        started = datetime.datetime.now(datetime.UTC)
        in_progress[:] = [step, started, query]
        return started

    # Read before this run's own row says finished, so a run never reads its
    # own window.
    since_year = search_since(bookkeeping, problem_domain, now)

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
                started_at = begin("search", query)
                found_for_query = 0
                for found in adapters.papers.search(query, since_year=since_year):
                    found_for_query += 1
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
                record_step(
                    bookkeeping,
                    run_id,
                    "search",
                    started_at,
                    "searched",
                    query=query,
                    detail={"found": found_for_query},
                )
        # Counted after the savepoint and not inside it, so a step that rolls
        # back cannot leave a count of rows that are no longer there.
        step_counts["papers"] = len(fresh_papers)
        step_counts["skipped"] = skipped

        # 2. Read the full text. A paper nobody can read says so in its own
        #    row, with a date for the next free try, and goes no further.
        readable = []
        attempted = 0
        started_at = begin("full_text")
        for paper_id, paper in fresh_papers:
            # The safety net, counted two ways. Papers it could read is the
            # rule, and attempts is the guard for the day every fetch fails,
            # because each failed attempt is still a request and a row.
            if len(readable) >= PAPER_LIMIT or attempted >= FETCH_LIMIT:
                step_counts["capped"] = 1
                break
            attempted += 1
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
        record_step(
            bookkeeping,
            run_id,
            "full_text",
            started_at,
            "read" if readable else "none",
            detail={"readable": len(readable), "found": len(fresh_papers)},
        )

        # 3. Pull the gap sentences out of each paper. Each one is stored word
        #    for word with no plain summary yet, because a summary is paid work
        #    and the free checks below may still throw the quote away.
        gaps = []
        for paper_id, full_text in readable:
            # Every paper here costs a paid call, and the run only needs
            # enough gaps for the proposals it came for. Issue 8 adds the free
            # checks, which throw some gaps away, so this will need a margin
            # once they exist.
            if len(gaps) >= PROPOSAL_LIMIT:
                step_counts["capped"] = 1
                break
            stored = []
            started_at = begin("find_gap_sentences")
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
            record_step(
                bookkeeping,
                run_id,
                "find_gap_sentences",
                started_at,
                "quoted" if stored else "no_gap",
                detail={"quotes": len(stored)},
            )

        # 4. Run the four free checks on the date, the quote, the title and the
        #    link, and drop what fails. Issue 8 owns them. They sit here, ahead
        #    of every paid step, so no model is paid to write about a quote a
        #    free check is about to throw away.

        # 5. Merge the gaps that say the same thing. Issue 9 owns it.

        # Steps 6 to 9 run once per gap, because one gap becomes one proposal.
        for quote_id, paper_id, gap in gaps:
            # The goal stop. Step 3 already stopped pulling gaps, so this is
            # the last gate rather than the first one.
            if len(proposal_ids) >= PROPOSAL_LIMIT:
                step_counts["capped"] = 1
                break

            # 6. Find what already exists. This runs before the proposal is
            #    written, because "how it differs" cannot be written before you
            #    know what it differs from. The rows wait for step 9, which is
            #    where the proposal they hang off is inserted.
            solutions = adapters.solutions.search(gap)

            # 7. Write the proposal, and say its quote again in plain words.
            started_at = begin("write_proposal")
            with connection.transaction():
                draft, cost = adapters.models.write_proposal(gap, solutions)
                record_cost(bookkeeping, run_id, "write_proposal", cost)
                summary, cost = adapters.models.plain_summary(gap.sentence)
                record_cost(bookkeeping, run_id, "plain_summary", cost)
                connection.execute(
                    "UPDATE quotes SET plain_summary = %s WHERE id = %s",
                    (summary, quote_id),
                )

            record_step(
                bookkeeping, run_id, "write_proposal", started_at, "written"
            )

            # 8. Score the proposal, so step 9 can store the score with it.
            started_at = begin("judge")
            with connection.transaction():
                score, cost = adapters.models.judge(draft)
                record_cost(bookkeeping, run_id, "judge", cost)
            record_step(
                bookkeeping,
                run_id,
                "judge",
                started_at,
                "scored",
                detail={"score": str(score)},
            )

            # 9. Route it. The proposal row is written once and complete, with
            #    its score already in it, and is left queued, which means no
            #    published date and no reject reason. The owner reviews the
            #    first twenty by hand.
            started_at = begin("route")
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
            record_step(
                bookkeeping,
                run_id,
                "route",
                started_at,
                "queued",
                detail={"proposal_id": proposal_id},
            )
            proposal_ids.append(proposal_id)
            step_counts["proposals"] += 1
    except Exception as error:
        # The step that died says so first, so the replay of issue 27 ends on
        # the step that broke rather than on the last one that worked.
        step, started_at, query = in_progress
        if step is not None:
            record_step(
                bookkeeping,
                run_id,
                step,
                started_at,
                "failed",
                query=query,
                detail={"error": str(error)},
            )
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
