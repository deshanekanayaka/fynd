"""Finding project ideas: search for papers, pull out what the authors say is
missing, then write and score an idea for each one.
"""

import dataclasses
import datetime
import decimal
import os
import urllib.error
import uuid

import psycopg
from psycopg.types.json import Jsonb

from fynd import checks, quotes, screen
from fynd.adapters import Adapters, Gap, ModelCost, Paper
from fynd.domains import OTHER, RESEARCH_DOMAINS, research_domain_for
from fynd.models import EmptyAnswer, ModelUnreachable, PaidCallFailed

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

# The lowest score a proposal may carry and still be read by a person. Below
# it the proposal is rejected, with the judge's own words as the reason.
#
# Four, and not the eight of the 3 December entry. Eight is the line that
# publishes a proposal on its own, which is issue 22, and this version
# publishes nothing: every proposal that clears this floor is left queued and
# `fynd publish` is run by hand. So the only line issue 12 decides is where a
# proposal is thrown away, and the two mistakes it can make are not the same
# size. A wrong rejection is permanent and sits in the one pile nobody reads.
# A wrong keep costs one read in a queue that has to be read anyway, because
# issue 16 needs twenty proposals with the owner's verdict beside each one,
# and the proposals near the line are where the judge and the owner will
# disagree. Nothing has measured this judge yet, so the line starts where a
# mistake is cheap and moves after the exam. (21 December)
LOWEST_SCORE_KEPT = decimal.Decimal(4)

# How many times the judge is asked when its answer comes back with no number.
# Three, because each try is paid for and a model that refuses twice is
# usually refusing the prompt and not the proposal. After the last try the
# proposal is kept and left queued with an empty score.
JUDGE_TRIES = 3

# How long a paper nobody could read waits before another try. A retry is one
# free request, so there is no need to give up on it.
RETRY_AFTER_DAYS = 90

# What Fynd's own runs may spend in one calendar month, in pounds. A visitor
# who brings a key spends their own money and is not counted here.
DEFAULT_MONTHLY_CAP_GBP = decimal.Decimal(10)

# What every run has spent since the first of this month. The month comes from
# called_at and not from the run, because a run that crosses midnight on the
# 31st would otherwise put its calls in the wrong month.
SPENT_THIS_MONTH = """
SELECT coalesce(sum(cost_gbp), 0) FROM model_calls
WHERE called_at >= date_trunc('month', now())
"""

# The outcomes that never change, so a later run skips the paper for good.
SETTLED_OUTCOMES = ("used", "no_gap", "too_old", "title_mismatch")


@dataclasses.dataclass(frozen=True)
class OpenStep:
    """The step a run is inside, held until the step ends or raises."""

    step: str
    started_at: datetime.datetime
    query: str | None
    paper_id: str | None


@dataclasses.dataclass
class RunSummary:
    """What one run did, for the person or the page that started it."""

    run_id: str
    problem_domain: str
    status: str
    step_counts: dict[str, int]
    proposal_ids: list[str]
    # What every run has spent this month, this one included. The month and
    # not the run, because the cap is a monthly promise.
    spent_this_month_gbp: decimal.Decimal = decimal.Decimal(0)


def new_id() -> str:
    """Make an id for a new row.

    Returns:
        A random id. Ids are random rather than counted, so the number of rows
        Fynd holds stays private.
    """
    return uuid.uuid4().hex


def monthly_cap_gbp() -> decimal.Decimal:
    """How much Fynd's own runs may spend in one calendar month.

    Returns:
        The cap in pounds, from FYND_MONTHLY_CAP_GBP when it is set, and ten
        pounds otherwise. A month of heavier work needs no code change.
    """
    written = os.environ.get("FYND_MONTHLY_CAP_GBP")
    return decimal.Decimal(written) if written else DEFAULT_MONTHLY_CAP_GBP


def spent_this_month(bookkeeping: psycopg.Connection) -> decimal.Decimal:
    """Add up what every run has spent since the first of the month.

    The rows ride on the bookkeeping connection, so a run that was rolled back
    still counts. It spent the money whatever happened to its work.

    Args:
        bookkeeping: The connection the records of every run ride on.

    Returns:
        The total in pounds, across runs, which is zero for a fresh month.
    """
    (spent,) = bookkeeping.execute(SPENT_THIS_MONTH).fetchone()
    return spent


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


def stored_gaps(
    connection: psycopg.Connection, paper_id: str, problem_domain: str
) -> list[tuple[str, Gap]]:
    """Read the quotes a paper carries, in this field, that no proposal used.

    A run that stopped at one of its two stops left papers with quotes and no
    proposal. Reading them back saves a full text fetch and a paid call, and
    it is the reason the quotes were stored at all.

    The field comes from the run that made the quote, because a paper carries
    no field of its own and one paper can be found by two fields. An idea
    takes the field of the run that writes it, so a sentence quoted while
    searching agriculture must not become a finance idea.

    Args:
        connection: The connection the work rides on.
        paper_id: The paper to read quotes for.
        problem_domain: The field this run is searching in.

    Returns:
        One pair of quote id and gap for each unused quote, oldest first. The
        order is the run that made the quote, because a quote id is random.
    """
    rows = connection.execute(
        """
        SELECT quotes.id, quotes.sentence, quotes.paper_section
        FROM quotes
        JOIN discovery_runs ON discovery_runs.id = quotes.discovery_run_id
        LEFT JOIN proposal_quotes ON proposal_quotes.quote_id = quotes.id
        WHERE quotes.paper_id = %s
          AND discovery_runs.problem_domain = %s
          AND proposal_quotes.quote_id IS NULL
        ORDER BY discovery_runs.started_at, quotes.id
        """,
        (paper_id, problem_domain),
    ).fetchall()
    return [
        (quote_id, Gap(sentence=sentence, paper_section=paper_section))
        for quote_id, sentence, paper_section in rows
    ]


def papers_with_stored_gaps(
    connection: psycopg.Connection, problem_domain: str
) -> list[tuple[str, Paper]]:
    """Papers this field has quoted and not finished, oldest quote first.

    One paper gives one idea per run, so a paper whose limitations section
    listed five of them leaves four sentences behind. Those sentences cost a
    paid call and are stored, so the next run writes them before it pays to
    read anything new.

    The field is read off the run that made the quote, because a paper
    carries no field of its own and an idea takes the field of the run that
    wrote it. Without that join, a sentence quoted in agriculture would
    become an idea in finance.

    Args:
        connection: The connection the work rides on.
        problem_domain: The field this run is searching in.

    Returns:
        One pair of paper id and paper for each paper with an unused quote,
        the paper whose first quote is oldest first.
    """
    rows = connection.execute(
        """
        SELECT papers.id, papers.source_id, papers.title, papers.authors,
               papers.year, papers.url, papers.category, papers.abstract
        FROM quotes
        JOIN discovery_runs ON discovery_runs.id = quotes.discovery_run_id
        JOIN papers ON papers.id = quotes.paper_id
        LEFT JOIN proposal_quotes ON proposal_quotes.quote_id = quotes.id
        WHERE discovery_runs.problem_domain = %s
          AND proposal_quotes.quote_id IS NULL
          AND NOT (papers.outcome = ANY(%s))
          -- A paper nobody could read, or whose link was dead, waits the
          -- RETRY_AFTER_DAYS the fresh path gives it. Without this line the
          -- stored quotes would walk it straight past its own retry date.
          AND (papers.retry_after IS NULL OR papers.retry_after <= now())
        GROUP BY papers.id
        ORDER BY min(discovery_runs.started_at)
        """,
        (problem_domain, list(SETTLED_OUTCOMES)),
    ).fetchall()
    return [
        (
            paper_id,
            Paper(
                source_id=source_id,
                title=title,
                authors=tuple(authors),
                year=year,
                url=url,
                category=category,
                abstract=abstract,
            ),
        )
        for paper_id, source_id, title, authors, year, url, category, abstract in rows
    ]


def record_step(
    bookkeeping: psycopg.Connection,
    run_id: str,
    step: str,
    started_at: datetime.datetime,
    outcome: str,
    query: str | None = None,
    paper_id: str | None = None,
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
        query: The seed query the step ran, or None.
        paper_id: The paper the step acted on, or None.
        detail: The numbers the replay of issue 27 shows.
    """
    # Both times come from the same clock, which is this one. Postgres now()
    # is the moment the transaction opened and not the moment of the write, so
    # a run whose records ride inside one transaction would store an end time
    # earlier than the start time it was handed.
    bookkeeping.execute(
        """
        INSERT INTO run_steps (
            id, discovery_run_id, step, query, paper_id, outcome,
            started_at, ended_at, detail
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            new_id(),
            run_id,
            step,
            query,
            paper_id,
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


def label_paper(
    connection: psycopg.Connection,
    paper_id: str,
    outcome: str,
    retry_after: datetime.datetime | None = None,
) -> None:
    """Write what happened to one paper, so a later run does not repeat it.

    Args:
        connection: The connection the work rides on. The label is work and
            not bookkeeping: a run whose rows are thrown away must not leave a
            paper labelled by work that no longer exists.
        paper_id: The paper to label.
        outcome: One of the values papers_outcome_known allows.
        retry_after: When to try the paper again, for an outcome the world can
            change, and None for one it cannot.
    """
    with connection.transaction():
        connection.execute(
            "UPDATE papers SET outcome = %s, retry_after = %s WHERE id = %s",
            (outcome, retry_after, paper_id),
        )


def drop_quotes(connection: psycopg.Connection, quote_ids: list[str]) -> None:
    """Delete the quote rows a free check threw away.

    Deleted and not kept, because a sentence credited to the wrong paper, or
    taken from a paper nothing may use, is not a fact. Leaving the rows would
    also hand them to the next run, which would read them and drop them again,
    and anything that later joins quotes to papers would show a sentence under
    a paper it does not belong to. The words live on in the step's detail,
    which is where the replay of issue 27 reads them.

    Only the quotes no proposal has cited ever reach this function, because
    those are the only ones a run is given.

    Args:
        connection: The connection the work rides on.
        quote_ids: The rows to delete, which may be none.
    """
    if not quote_ids:
        return
    with connection.transaction():
        connection.execute("DELETE FROM quotes WHERE id = ANY(%s)", (quote_ids,))


class RunRefused(Exception):
    """Raised when a run must not start, and nothing has been written."""


def refuse_without_research_domains(bookkeeping: psycopg.Connection) -> None:
    """Stop the run if the research domain names were never written.

    One query, run once before the first paid call. The alternative is a
    foreign key violation at step 9, after two paid calls per proposal.

    Args:
        bookkeeping: The connection to ask. The committed rows are what
            matters, which is what this connection reads.

    Raises:
        RunRefused: If any name the mapping can produce is not a
            row, naming the command that writes them.
    """
    held = {
        name
        for (name,) in bookkeeping.execute(
            "SELECT name FROM research_domains WHERE name = ANY(%s)",
            (list(RESEARCH_DOMAINS),),
        ).fetchall()
    }
    missing = [name for name in RESEARCH_DOMAINS if name not in held]
    if missing:
        raise RunRefused(
            f"{len(missing)} research domain names are not in the database, "
            f"starting with {missing[0]!r}. Run `fynd seed` first."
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
    cap = monthly_cap_gbp()
    # "capped" says a stop fired, which is what keeps search_since from moving
    # the window past papers this run never read.
    step_counts = {
        "papers": 0,
        "skipped": 0,
        "unreadable": 0,
        "unreachable": 0,
        "quotes": 0,
        # Sentences a model said it quoted and the paper does not hold.
        "invented": 0,
        # What the four free checks of issue 8 threw away. The first three are
        # whole papers and the fourth is single quotes, because a bad date,
        # title or link is a fact about the paper and a sentence the paper
        # does not hold is one bad sentence. (27 November)
        "too_old": 0,
        "title_mismatch": 0,
        "link_dead": 0,
        "no_gap": 0,
        "quotes_dropped": 0,
        # Papers the model said are about something else, so the run wrote no
        # idea off them. Per field and not per paper: the same paper may be
        # about healthcare, and nothing on its row says otherwise.
        # (27 December)
        "off_topic": 0,
        # Papers nobody answered the field question about, because the model
        # could not be reached or the call failed. They stay pending and the
        # next run asks again, because an unanswered screen is never a pass.
        "unscreened": 0,
        # Set when the month's spend stopped the run, so the record says which
        # of the three stops fired.
        "capped_by_money": 0,
        # Every proposal row this run wrote, in any pile, because nothing
        # written is ever lost. The two counters below say how that total
        # splits.
        "proposals": 0,
        # How many papers gave this run an idea it kept. One paper gives one
        # idea per run, so on a healthy run this equals the ideas. It is in
        # the summary because the run of 25 December wrote four ideas off one
        # paper and nothing in the record said so. (issue 54)
        "papers_with_ideas": 0,
        # Proposals the judge scored below LOWEST_SCORE_KEPT, each one stored
        # with the judge's words as its reject reason.
        "rejected": 0,
        # Proposals the judge answered with no number at all, after every try.
        # They are queued with an empty score, and the publish step refuses
        # them until one arrives.
        "unscored": 0,
        # Drafts that claimed something about the whole paper, which one
        # quoted sentence cannot support. Rejected by free code before the
        # judge is paid to say the same thing. (31 December)
        "whole_paper_claim": 0,
        # Proposals whose arXiv category fynd.domains does not hold, so they
        # carry 'other'. One of the two free counters the 14 December entry
        # watches: when this climbs, the mapping earns another name.
        "unmapped_category": 0,
        "capped": 0,
    }
    proposal_ids: list[str] = []
    # Proposals that cleared the cut line, which is what the goal stop counts.
    # A rejected proposal is a row the run wrote and not an idea it came for,
    # so a run of four rejections keeps reading papers. Named in full because
    # the quote check below already holds the quotes it kept in `kept`.
    kept_proposals = 0
    now = datetime.datetime.now(datetime.UTC)

    # The step the run is inside right now, so the step that raises still
    # leaves a row for the replay to show. Without it the story stops one step
    # early, exactly where the reader most needs it.
    open_step: OpenStep | None = None

    def begin(
        step: str, query: str | None = None, paper_id: str | None = None
    ) -> None:
        """Say which step the run entered, which query it ran, which paper."""
        nonlocal open_step
        open_step = OpenStep(
            step=step,
            started_at=datetime.datetime.now(datetime.UTC),
            query=query,
            paper_id=paper_id,
        )

    def end(outcome: str, detail: dict | None = None) -> None:
        """Write the row for the step that just ended, and close it."""
        nonlocal open_step
        assert open_step is not None, "end was called with no step open"
        record_step(
            bookkeeping,
            run_id,
            open_step.step,
            open_step.started_at,
            outcome,
            query=open_step.query,
            paper_id=open_step.paper_id,
            detail=detail,
        )
        open_step = None

    # `fynd migrate` writes the column and `fynd seed` writes the names, so a
    # database that had only the first holds neither. Asked before anything is
    # paid for, because the foreign key would otherwise refuse the proposal at
    # step 9, after two paid calls. (14 December)
    refuse_without_research_domains(bookkeeping)

    # Beside it, and before anything is paid for, for the same reason: a field
    # with no sentence saying what it means cannot be screened at all, and
    # every paper of the run would be asked about against an empty line.
    # (27 December)
    screen.refuse_without_field_meaning(bookkeeping, problem_domain)

    # The sentence every screen of this run is asked with, read once. The
    # refusal above is what makes this a pair and never None. The version
    # rides with it, because an answer is stored and reused against one
    # wording only.
    meaning_version, field_meaning = screen.newest_meaning(
        bookkeeping, problem_domain
    )

    # Read before this run's own row says finished, so a run never reads its
    # own window.
    since_year = search_since(bookkeeping, problem_domain, now)

    # The earliest year check 1 of step 4 accepts. It is the five year window
    # and not this run's search window, because a second run in a domain asks
    # the service only for what is new, and the date check is a fact about the
    # paper rather than a fact about the run.
    oldest_year = now.year - SEARCH_YEARS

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
            seen: set[str] = set()
            for (query,) in queries:
                begin("search", query)
                found_for_query = 0
                for found in adapters.papers.search(query, since_year=since_year):
                    found_for_query += 1
                    connection.execute(
                        """
                        INSERT INTO papers (
                            id, source_id, title, authors, year, url, category,
                            abstract
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (source_id) DO UPDATE
                            SET category = coalesce(
                                    papers.category, EXCLUDED.category
                                ),
                                abstract = coalesce(
                                    papers.abstract, EXCLUDED.abstract
                                )
                            WHERE papers.category IS NULL
                               OR papers.abstract IS NULL
                        """,
                        (
                            new_id(),
                            found.source_id,
                            found.title,
                            list(found.authors),
                            found.year,
                            found.url,
                            found.category,
                            found.abstract,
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
                    # Two queries often return the same paper, and reading
                    # it twice in one run would pay twice for one answer.
                    if paper_id in seen:
                        skipped += 1
                        continue
                    seen.add(paper_id)
                    fresh_papers.append((paper_id, found))
                end("searched", {"found": found_for_query})
        # Counted after the savepoint and not inside it, so a step that rolls
        # back cannot leave a count of rows that are no longer there.
        step_counts["papers"] = len(fresh_papers)
        step_counts["skipped"] = skipped

        # Papers an earlier run in this field quoted and did not finish.
        # Their sentences are paid for and stored, so this run writes them
        # before it pays to read anything new. Read after the search and not
        # before it, because the search fills in a category the paper's row
        # was missing, and the loop below reads the category off this copy.
        # A paper the search just found is already in the list above.
        # (issue 54)
        waiting = [
            (paper_id, paper)
            for paper_id, paper in papers_with_stored_gaps(connection, problem_domain)
            if paper_id not in seen
        ]

        # Steps 2 to 9 run one paper at a time, and not one step at a time.
        # The goal stop can only fire first if a proposal is finished before
        # the next paper is read, and a visitor watching the run sees the
        # first proposal while the rest are still being read.
        readable = 0
        attempted = 0
        for paper_id, paper in [*waiting, *fresh_papers]:
            if kept_proposals >= PROPOSAL_LIMIT:
                # The goal stop. The run has what it came for.
                step_counts["capped"] = 1
                break
            if readable >= PAPER_LIMIT or attempted >= FETCH_LIMIT:
                # The safety net, counted two ways. Papers it could read is
                # the rule, and attempts is the guard for the day every fetch
                # fails, because each failed attempt is still a request.
                step_counts["capped"] = 1
                break

            # The paper's own words, in the one spelling, for the two checks
            # of step 4 that search them. It stays None for a paper this run
            # did not read, and that matters: without the sentinel the loop
            # would still be holding the last paper's words and check the
            # wrong document.
            paper_in_one_spelling = None

            # Quotes this paper already carries, from an earlier run that
            # stopped before it used them. Reusing them skips a fetch and a
            # paid call, which is the whole point of storing them.
            gaps = stored_gaps(connection, paper_id, problem_domain)

            # Check 1 of the four, which sits here and not with the other
            # three below because it is the only one that needs no words. The
            # order of the four is their cost, and the cheapest one belongs
            # before the fetch and before the paid call, so a run never pays
            # to read a paper it is about to drop. (27 November)
            begin("check_date", paper_id=paper_id)
            if checks.is_too_old(paper.year, oldest_year):
                # No retry date, because a paper never gets younger.
                drop_quotes(connection, [quote_id for quote_id, _ in gaps])
                label_paper(connection, paper_id, "too_old")
                step_counts["too_old"] += 1
                end("too_old", {"year": paper.year, "oldest": oldest_year})
                continue
            end("passed", {"year": paper.year})

            # Check 5, and the first one that costs money. A model reads the
            # title and the abstract and says whether the paper is about the
            # field this run is searching, because nothing else can: arXiv
            # files by academic subject and agriculture, healthcare and energy
            # are parts of the world and not subjects. It sits here, after the
            # free date check and before the fetch and the two expensive calls,
            # which is the cheapest-first order of the four checks above.
            # Found on 26 December, when eight of eighteen graded ideas sat in
            # a field their paper never mentions.
            field_verdict = screen.stored_answer(
                connection,
                paper_id,
                problem_domain,
                meaning_version,
                adapters.models.field_prompt_version,
            )
            already_answered = field_verdict is not None
            if field_verdict is None:
                # The money stop again, because this is now the first paid
                # call of the loop and the one below sits behind the fetch. A
                # run that starts with the cap already spent would otherwise
                # pay for a screen of every paper it found.
                spent = spent_this_month(bookkeeping)
                if spent >= cap:
                    step_counts["capped"] = 1
                    step_counts["capped_by_money"] = 1
                    break
            begin("check_field", paper_id=paper_id)
            if field_verdict is None:
                try:
                    field_verdict, cost = adapters.models.is_about_field(
                        paper, problem_domain, field_meaning
                    )
                except (
                    ModelUnreachable,
                    urllib.error.URLError,
                    TimeoutError,
                ) as error:
                    # Nothing answered, which says nothing about the paper, so
                    # nothing is stored and its row keeps outcome 'pending'.
                    # The same split the fetch step makes.
                    step_counts["unscreened"] += 1
                    end("unscreened", {"error": str(error)})
                    continue
                except PaidCallFailed as failure:
                    # The money left the account whatever arrived, so the row
                    # is written anyway and the cap stays honest. The paper is
                    # still unanswered, and an unanswered screen is never read
                    # as a pass.
                    record_cost(bookkeeping, run_id, "check_field", failure.cost)
                    step_counts["unscreened"] += 1
                    end("unscreened", {"error": str(failure)})
                    continue
                record_cost(bookkeeping, run_id, "check_field", cost)
                screen.record_answer(
                    connection,
                    paper_id,
                    problem_domain,
                    meaning_version,
                    field_verdict,
                    cost.model,
                    adapters.models.field_prompt_version,
                )
            if not field_verdict.is_about:
                # The quotes go, because a sentence from a paper this field
                # may not use is a sentence no idea here can stand on. The
                # paper itself is not labelled: papers.outcome is one value
                # per paper, and labelling it here would shut the paper for
                # every other field too.
                drop_quotes(connection, [quote_id for quote_id, _ in gaps])
                step_counts["off_topic"] += 1
                end("off_topic", {"reason": field_verdict.reason})
                continue
            end(
                "reused" if already_answered else "passed",
                {"reason": field_verdict.reason},
            )

            if gaps:
                # Counted like a paper the run read, because the safety net
                # asks how many papers this run worked on and the steps below
                # cost the same whether the sentences were read today or
                # stored by an earlier run.
                readable += 1
                begin("find_gap_sentences", paper_id=paper_id)
                end("reused", {"quotes": len(gaps)})
            else:
                # 2. Read the full text. A paper nobody can read says so in
                #    its own row, with a date for the next free try, and goes
                #    no further.
                begin("full_text", paper_id=paper_id)
                attempted += 1
                try:
                    read = adapters.full_text.fetch(paper)
                except (urllib.error.URLError, TimeoutError) as error:
                    # The service could not be reached, which says nothing
                    # about the paper. Its row keeps outcome 'pending', so a
                    # later run starts it again, and this run carries on with
                    # the papers it can still read.
                    step_counts["unreachable"] += 1
                    end("unreachable", {"error": str(error)})
                    continue
                with connection.transaction():
                    if read is None:
                        connection.execute(
                            "UPDATE papers SET outcome = 'unreadable', "
                            "retry_after = now() + %s WHERE id = %s",
                            (datetime.timedelta(days=RETRY_AFTER_DAYS), paper_id),
                        )
                    else:
                        # The route and not the paper's page, because the
                        # fetch rate per route is what issue 6 is measured by.
                        connection.execute(
                            "UPDATE papers SET full_text_source = %s WHERE id = %s",
                            (read.route, paper_id),
                        )
                if read is None:
                    step_counts["unreadable"] += 1
                    # No route is named, because every route was tried and
                    # none of them read the paper.
                    end("unreadable", {"found": False})
                    continue
                readable += 1
                full_text = read.text
                # The one string the check searches and the positions count
                # into, built from the sections the model is about to read.
                paper_in_one_spelling, starts = quotes.join_sections(
                    read.heading_and_words
                )
                end("read", {"route": read.route, "address": read.source_url})

                # 3. Pull the gap sentences out of the paper. Each one is
                #    stored word for word with no plain summary yet, because a
                #    summary is paid work and the free checks below may still
                #    throw the quote away.
                #
                #    A sentence the paper does not hold is dropped here and
                #    not stored, because a quote keeps the position it was
                #    found at. So check 2 of step 4 has nothing left to drop
                #    on this path, and no words to search on the reuse path.

                # The money stop, which is the ten pound cap of issue 4. It
                # is read from model_calls, so it counts what every run has
                # spent this month and not what this run has spent. Checked
                # before the call and not after it, because a call that was
                # made is already paid for.
                spent = spent_this_month(bookkeeping)
                if spent >= cap:
                    step_counts["capped"] = 1
                    step_counts["capped_by_money"] = 1
                    break

                begin("find_gap_sentences", paper_id=paper_id)
                invented = 0
                with connection.transaction():
                    sentences, cost = adapters.models.find_gap_sentences(full_text)
                    record_cost(bookkeeping, run_id, "find_gap_sentences", cost)
                    for sentence in sentences:
                        at = quotes.position_in(sentence, paper_in_one_spelling)
                        if at is None:
                            invented += 1
                            continue
                        gap = Gap(
                            sentence=sentence,
                            # Where the code found it, not where a model said
                            # it was. (10 December)
                            paper_section=quotes.section_at(at, starts),
                        )
                        quote_id = new_id()
                        connection.execute(
                            "INSERT INTO quotes (id, paper_id, sentence, "
                            "paper_section, char_start, source_copy, "
                            "prompt_version, model, discovery_run_id) "
                            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                            (
                                quote_id,
                                paper_id,
                                gap.sentence,
                                gap.paper_section,
                                at,
                                read.source_url,
                                adapters.models.gap_prompt_version,
                                cost.model,
                                run_id,
                            ),
                        )
                        gaps.append((quote_id, gap))
                step_counts["quotes"] += len(gaps)
                step_counts["invented"] += invented
                end(
                    "quoted" if gaps else "no_gap",
                    {"quotes": len(gaps), "invented": invented},
                )

            # 4. Checks 2, 3 and 4, in the order of their cost, which is the
            #    quote, the title and then the link. They sit ahead of every
            #    paid step, so no model is paid to write about a quote a free
            #    check is about to throw away. Check 1 ran above, before the
            #    fetch. The rules are in fynd.checks. (27 November)
            begin("check_quote", paper_id=paper_id)
            if paper_in_one_spelling is None:
                # The words are not in memory, because these quotes came from
                # an earlier run and this one paid nothing to read the paper
                # again. Every one of them already passed this same check at
                # the moment step 3 stored it, which is why a quote row holds
                # a position at all. Checking a stored sentence against a
                # fresh copy is the re-check of NFR3 and not this step.
                end("not_read", {"quotes": len(gaps)})
            else:
                kept, dropped = checks.quotes_in_the_paper(
                    gaps, paper_in_one_spelling
                )
                drop_quotes(connection, [quote_id for quote_id, _ in dropped])
                step_counts["quotes_dropped"] += len(dropped)
                gaps = kept
                end(
                    "checked" if kept else "no_gap",
                    {
                        "kept": len(kept),
                        "dropped": [gap.sentence for _, gap in dropped],
                    },
                )

            begin("check_title", paper_id=paper_id)
            if paper_in_one_spelling is None:
                end("not_read")
            elif not checks.title_is_in(paper.title, paper_in_one_spelling):
                # A different document was read, so every sentence taken out
                # of it belongs to somebody else's paper.
                drop_quotes(connection, [quote_id for quote_id, _ in gaps])
                label_paper(connection, paper_id, "title_mismatch")
                step_counts["title_mismatch"] += 1
                end("title_mismatch", {"title": paper.title})
                continue
            else:
                end("passed")

            if not gaps:
                # Readable, the right paper, and not one sentence of it
                # survived. That never changes, so the paper is finished with.
                # A paper step 3 found no sentence in at all arrives here too,
                # which is where issue 7 left this outcome.
                #
                # Below the title check and not above it, because a wrong
                # document also yields no gap sentence about this paper, and
                # labelling that no_gap would settle the real paper on
                # evidence from another one.
                label_paper(connection, paper_id, "no_gap")
                step_counts["no_gap"] += 1
                continue

            begin("check_link", paper_id=paper_id)
            opens = adapters.links.opens(paper.url)
            if opens is None:
                # Nothing answered, which says nothing about the paper. Its
                # row keeps outcome 'pending' and the next run asks again,
                # which is the same split the fetch step makes.
                step_counts["unreachable"] += 1
                end("unreachable", {"url": paper.url})
                continue
            if not opens:
                label_paper(
                    connection,
                    paper_id,
                    "link_dead",
                    now + datetime.timedelta(days=RETRY_AFTER_DAYS),
                )
                step_counts["link_dead"] += 1
                end("link_dead", {"url": paper.url})
                continue
            end("opened", {"url": paper.url})

            # Every check passed, so this paper has given at least one
            # sentence a reader can find. 'quoted' and not 'used', because no
            # proposal cites it yet and the run can still stop before one
            # does. A 'quoted' paper is not settled, so the next run finds
            # these stored sentences instead of paying to read the paper
            # again. The route step below writes 'used'. (migration 006)
            label_paper(connection, paper_id, "quoted")

            # 5. Merge the gaps that say the same thing. Issue 9 owns it.

            # The money stop again, ahead of the two expensive calls, which
            # are the writer at step 7 and the judge at step 8. The check
            # above guards only the path that read the paper: a run reusing
            # quotes an earlier run stored skips the gap step altogether, and
            # would otherwise reach both paid calls with nobody asking what
            # the month has spent. Checked before the calls and not after,
            # because a call that was made is already paid for. (21 December)
            spent = spent_this_month(bookkeeping)
            if spent >= cap:
                step_counts["capped"] = 1
                step_counts["capped_by_money"] = 1
                break

            # Ideas this paper has given the run. One is the limit: a paper
            # whose limitations section lists five of them would otherwise
            # fill the run on its own, which is what arXiv 2601.02065 did on
            # 25 December. Its other sentences stay stored, and a later run
            # writes them without paying to read the paper again. A rejected
            # proposal is not an idea, so the paper's next sentence still
            # gets its turn. (issue 54)
            ideas_from_this_paper = 0

            # Steps 6 to 9 run once per gap, because one gap becomes one
            # proposal.
            for quote_id, gap in gaps:
                if kept_proposals >= PROPOSAL_LIMIT:
                    step_counts["capped"] = 1
                    break
                if ideas_from_this_paper:
                    break

                # 6. Find what already exists. This runs before the proposal
                #    is written, because "how it differs" cannot be written
                #    before you know what it differs from. The rows wait for
                #    step 9, which is where the proposal they hang off is
                #    inserted.
                begin("existing_solutions", paper_id=paper_id)
                solutions = adapters.solutions.search(gap)
                end("searched", {"found": len(solutions)})

                # 7. Write the proposal, and say its quote again in plain
                #    words. A call that failed after the provider charged for
                #    it still gets its model_calls row, because the money left
                #    the account whatever the answer was. (14 December)
                begin("write_proposal", paper_id=paper_id)
                try:
                    with connection.transaction():
                        draft, cost = adapters.models.write_proposal(gap, solutions)
                        record_cost(bookkeeping, run_id, "write_proposal", cost)
                        summary, cost = adapters.models.plain_summary(gap.sentence)
                        record_cost(bookkeeping, run_id, "plain_summary", cost)
                        connection.execute(
                            "UPDATE quotes SET plain_summary = %s WHERE id = %s",
                            (summary, quote_id),
                        )
                except PaidCallFailed as failure:
                    # The bookkeeping connection commits on its own, so this
                    # row survives the rollback that throws the work away.
                    record_cost(bookkeeping, run_id, "write_proposal", failure.cost)
                    raise
                end("written")

                # 8. Score the proposal, so step 9 can store the score and
                #    the reason with it. The quote and the paper go in beside
                #    the draft, because four of the five goals the judge
                #    scores against are claims about evidence and not about
                #    writing.
                #
                #    An answer with no number in it is asked again, up to
                #    JUDGE_TRIES times, and every try writes its own
                #    model_calls row, because every try was paid for. After
                #    the last one the proposal is still written and left
                #    queued with an empty score, because the writer call
                #    before it is the expensive one and throwing the row away
                #    would lose work already paid for. (21 December)
                # The one thing free code can see before the judge is paid to
                # see it: a draft saying what the paper as a whole stopped at,
                # off one quoted sentence. Measured on the eighteen graded
                # proposals of 26 December, where it was the single reason the
                # judge rejected five ideas the owner kept. The writer prompt
                # no longer invites the phrase, so this is the net, and a
                # draft it catches is rejected with the words that tripped it.
                # (31 December)
                claimed = checks.claims_about_the_whole_paper(draft.how_it_differs)
                verdict = None
                if claimed is not None:
                    step_counts["whole_paper_claim"] += 1
                    begin("whole_paper_claim", paper_id=paper_id)
                    end("whole_paper_claim", {"words": claimed})
                else:
                    begin("judge", paper_id=paper_id)
                    for _ in range(JUDGE_TRIES):
                        try:
                            verdict, cost = adapters.models.judge(draft, gap, paper)
                            record_cost(bookkeeping, run_id, "judge", cost)
                            break
                        except PaidCallFailed as failure:
                            # The money left the account whatever arrived, so
                            # the row is written before anything is decided
                            # about it.
                            record_cost(bookkeeping, run_id, "judge", failure.cost)
                            if not isinstance(failure, EmptyAnswer):
                                # A ceiling that is too low is a fault in Fynd
                                # and not an answer the judge would not give,
                                # so asking again would pay for the same
                                # cut-off answer.
                                raise
                    if verdict is None:
                        step_counts["unscored"] += 1
                        end("no_score", {"tries": JUDGE_TRIES})
                    else:
                        end(
                            "scored",
                            {"score": str(verdict.score), "reason": verdict.reason},
                        )

                # 9. Route it. The proposal row is written once and
                #    complete, with its score and the judge's reason already
                #    in it, and it lands in exactly one pile.
                #
                #    Which column the reason goes in is which pile the row is
                #    in. A proposal below the cut line puts the judge's words
                #    in reject_reason, which is the column the generated
                #    status reads, so a reader asking why it was rejected gets
                #    the judge's own sentence. One above the line puts them in
                #    judge_reason and has no reject reason at all, which
                #    leaves it queued. Nothing is published here: the publish
                #    date stays empty until `fynd publish` is run by hand, and
                #    issue 22 is what removes the hand. (21 December)
                #
                #    The research domain is read off the paper's own arXiv
                #    category here, and not out of the draft. The writer no
                #    longer names one. A category fynd.domains does not hold
                #    lands on 'other' and is counted, which is how the list
                #    earns its next name. (14 December)
                begin("route", paper_id=paper_id)
                research_domain = research_domain_for(paper.category)
                rejected = claimed is not None or (
                    verdict is not None and verdict.score < LOWEST_SCORE_KEPT
                )
                # A proposal with no verdict carries neither reason, because
                # the judge said nothing to store. Its empty score is what the
                # publish step refuses it on.
                judge_reason = (
                    None if verdict is None or rejected else verdict.reason
                )
                # A draft caught by the check above carries the words that
                # tripped it, so the rejected pile says what was wrong in the
                # same column the judge's own sentence goes in.
                if claimed is not None:
                    reject_reason = (
                        "The proposal claims something about the whole paper, "
                        f'which one quoted sentence cannot support: "{claimed}".'
                    )
                else:
                    reject_reason = verdict.reason if rejected else None
                with connection.transaction():
                    proposal_id = new_id()
                    connection.execute(
                        """
                        INSERT INTO proposals (
                            id, title, problem, how_it_differs, getting_started,
                            problem_domain, research_domain, judge_score,
                            judge_reason, reject_reason, discovery_run_id
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            proposal_id,
                            draft.title,
                            draft.problem,
                            draft.how_it_differs,
                            draft.getting_started,
                            problem_domain,
                            research_domain,
                            verdict.score if verdict else None,
                            judge_reason,
                            reject_reason,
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
                            "INSERT INTO existing_solutions (id, proposal_id, "
                            "name, url, kind) VALUES (%s, %s, %s, %s, %s)",
                            (
                                new_id(),
                                proposal_id,
                                solution.name,
                                solution.url,
                                solution.kind,
                            ),
                        )
                    # The paper is settled only once every sentence it gave
                    # has a proposal. 'used' is a settled outcome, so writing
                    # it here with sentences still unread would shut the
                    # paper for good and throw away work already paid for.
                    if not stored_gaps(connection, paper_id, problem_domain):
                        connection.execute(
                            "UPDATE papers SET outcome = 'used' WHERE id = %s",
                            (paper_id,),
                        )
                end(
                    "rejected" if rejected else "queued",
                    {
                        "proposal_id": proposal_id,
                        "research_domain": research_domain,
                        "category": paper.category,
                    },
                )
                proposal_ids.append(proposal_id)
                step_counts["proposals"] += 1
                if rejected:
                    step_counts["rejected"] += 1
                else:
                    kept_proposals += 1
                    # Counted before the paper's own count goes up, so the
                    # number stays a count of papers. Incrementing it per
                    # kept idea would make it equal the ideas, and on the run
                    # of 25 December it would have said four papers.
                    if ideas_from_this_paper == 0:
                        step_counts["papers_with_ideas"] += 1
                    ideas_from_this_paper += 1
                # Counted after the savepoint, for the reason the search step
                # gives above: a count of rows the transaction threw away is
                # worse than no count.
                if research_domain == OTHER:
                    step_counts["unmapped_category"] += 1
    except Exception as error:
        # The step that died says so first, so the replay of issue 27 ends on
        # the step that broke rather than on the last one that worked.
        if open_step is not None:
            end("failed", {"error": str(error)})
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
        spent_this_month_gbp=spent_this_month(bookkeeping),
    )
