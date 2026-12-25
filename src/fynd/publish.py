"""Putting one approved idea on the website. The database is marked first and
the pages are built from it second.

This module also writes the JSON file the pages are built from, because the
file is the same read as the one publish makes. One owner, so the two can
never disagree about what a published idea holds.
"""

import dataclasses
import decimal
import json
import pathlib

import psycopg

from fynd.adapters import (
    Adapters,
    CitedQuote,
    PublishedProposal,
    SiteExport,
    Solution,
)


class PublishRefused(Exception):
    """Raised when a proposal must not go live, and nothing has been written."""


def refuse_without_summary(proposal_id: str, plain_summary: str | None) -> None:
    """Refuse a proposal whose quote has no plain summary.

    An empty summary on a live page would break the one promise the catalog
    makes to a reader who does not read papers, so the proposal waits in the
    queue instead.

    Args:
        proposal_id: The proposal the quote belongs to.
        plain_summary: The summary read out of the database.

    Raises:
        PublishRefused: If the summary is missing or holds only spaces.
    """
    if plain_summary is None or not plain_summary.strip():
        raise PublishRefused(
            f"Proposal {proposal_id} cites a quote with no plain summary."
        )


def refuse_without_score(
    proposal_id: str, judge_score: decimal.Decimal | None
) -> None:
    """Refuse a proposal the judge never gave a number to.

    Migration 008 lets the score box sit empty, so that a proposal the judge
    would not score is kept and queued rather than thrown away. The guard the
    column used to hold moves here: an unscored proposal is the one thing that
    must not reach a reader, because the score is the only thing standing
    between a weak idea and the page. (21 December)

    Args:
        proposal_id: The proposal going live.
        judge_score: The score read out of the database.

    Raises:
        PublishRefused: If the proposal carries no score.
    """
    if judge_score is None:
        raise PublishRefused(
            f"Proposal {proposal_id} has no judge score. The judge answered "
            "with no number, so it waits in the queue."
        )


def read_site(connection: psycopg.Connection) -> SiteExport:
    """Read everything the site shows out of the database.

    Args:
        connection: The open database connection.

    Returns:
        The export the host builds its pages from. It holds every published
        proposal, so a rebuild from the database gives the same site again.
    """
    proposals = []
    domains = []
    rows = connection.execute(
        """
        SELECT id, published_at, title, problem, how_it_differs,
               getting_started, problem_domain, research_domain
        FROM proposals WHERE status = 'published' ORDER BY published_at, id
        """
    ).fetchall()
    for row in rows:
        (
            proposal_id,
            published_at,
            title,
            problem,
            differs,
            getting_started,
            problem_domain,
            research_domain,
        ) = row
        quote_rows = connection.execute(
            """
            SELECT q.sentence, q.plain_summary, p.title, p.url, p.year
            FROM proposal_quotes pq
            JOIN quotes q ON q.id = pq.quote_id
            JOIN papers p ON p.id = q.paper_id
            WHERE pq.proposal_id = %s ORDER BY q.id
            """,
            (proposal_id,),
        ).fetchall()
        quotes = []
        for sentence, plain_summary, paper_title, paper_url, paper_year in quote_rows:
            # Checked again here, because this reads every published proposal
            # and not only the one going live. An earlier proposal whose
            # summary was taken away would otherwise reach the host as an
            # empty box and fail there, halfway through a build.
            refuse_without_summary(proposal_id, plain_summary)
            quotes.append(
                CitedQuote(
                    sentence=sentence,
                    plain_summary=plain_summary,
                    paper_title=paper_title,
                    paper_url=paper_url,
                    paper_year=paper_year,
                )
            )

        solution_rows = connection.execute(
            "SELECT name, url, kind FROM existing_solutions "
            "WHERE proposal_id = %s ORDER BY id",
            (proposal_id,),
        ).fetchall()
        solutions = []
        for name, url, kind in solution_rows:
            solutions.append(Solution(name=name, url=url, kind=kind))

        proposals.append(
            PublishedProposal(
                id=proposal_id,
                # Written out as text, because the pages read JSON and JSON
                # has no date. The field page sorts on this string, which
                # works because an ISO 8601 date sorts the same way as the
                # date it names.
                published_at=published_at.isoformat(),
                title=title,
                problem=problem,
                how_it_differs=differs,
                getting_started=getting_started,
                problem_domain=problem_domain,
                research_domain=research_domain,
                quotes=tuple(quotes),
                solutions=tuple(solutions),
            )
        )
        if problem_domain not in domains:
            domains.append(problem_domain)

    return SiteExport(proposals=tuple(proposals), domains=tuple(domains))


def write_export(site: SiteExport, path: pathlib.Path) -> pathlib.Path:
    """Write the whole site to one JSON file, which the pages are built from.

    This file is the only agreement between the pipeline and the pages. The
    build reads it and asks no database, so a page can show nothing the
    database did not already say. (28 November)

    Args:
        site: Everything the site shows, as read_site read it.
        path: Where the file goes. Its folder is created if it is missing.

    Returns:
        The path written.
    """
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # asdict and not a hand written mapping, so that a new field on a record
    # reaches the file without a second place to remember. The pages check
    # the shape of what arrives, which is where a rename is caught.
    path.write_text(json.dumps(dataclasses.asdict(site), indent=2) + "\n")
    return path


def publish(proposal_id: str, adapters: Adapters) -> list[pathlib.Path]:
    """Put one proposal live, and rebuild the site from the database.

    Args:
        proposal_id: The proposal to publish.
        adapters: Everything outside Fynd this command touches, and the
            database connection it writes through.

    Returns:
        The files the host wrote.

    Raises:
        PublishRefused: If the proposal does not exist, if it was rejected, if
            the judge gave it no score, or if a quote it cites has no plain
            summary. Nothing is written, so the proposal stays queued.
    """
    connection = adapters.connection

    row = connection.execute(
        "SELECT reject_reason, judge_score FROM proposals WHERE id = %s",
        (proposal_id,),
    ).fetchone()
    if row is None:
        raise PublishRefused(f"There is no proposal with the id {proposal_id}.")
    # A rejected proposal is refused here rather than by the database. The
    # proposals_one_pile check would raise CheckViolation instead, which the
    # caller does not expect and which leaves the transaction unusable.
    reject_reason, judge_score = row
    if reject_reason is not None:
        raise PublishRefused(f"Proposal {proposal_id} was rejected: {reject_reason}")
    refuse_without_score(proposal_id, judge_score)
    cited = connection.execute(
        "SELECT q.plain_summary FROM proposal_quotes pq "
        "JOIN quotes q ON q.id = pq.quote_id WHERE pq.proposal_id = %s",
        (proposal_id,),
    ).fetchall()

    # The refusal comes before any write, so a refused proposal stays queued.
    for (plain_summary,) in cited:
        refuse_without_summary(proposal_id, plain_summary)

    # The database is written before anything is built, because the database is
    # the truth and the pages are a copy of it. A failed build then loses
    # nothing and a rebuild gives the same files. published_at IS NULL, so
    # publishing twice does not move the date, and status is a generated column,
    # so it is never written.
    connection.execute(
        "UPDATE proposals SET published_at = now() "
        "WHERE id = %s AND published_at IS NULL",
        (proposal_id,),
    )

    # The export is read back out of the database rather than carried in
    # memory, so the pages can only ever show what the database already says.
    site = read_site(connection)

    # The host takes the whole site and decides the page set itself, because
    # the real host is a static export that works that way.
    return adapters.host.publish(site)
