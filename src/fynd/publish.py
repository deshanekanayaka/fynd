"""Putting one approved idea on the website.

The database is marked first and the pages are built second, because the
database is the truth and the pages are only a copy of it. That order means a
build that fails loses nothing, since building again from the database gives the
same pages back.

An idea whose quoted sentences have not been put into plain words yet is refused
and stays in the queue, because a quote with no plain wording is the one thing
the catalog promises never to show.
"""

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
        SELECT id, title, problem, how_it_differs, getting_started,
               problem_domain, research_domain
        FROM proposals WHERE status = 'published' ORDER BY published_at, id
        """
    ).fetchall()
    for row in rows:
        (
            proposal_id,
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


def publish(proposal_id: str, adapters: Adapters) -> list[pathlib.Path]:
    """Put one proposal live, and rebuild the site from the database.

    Args:
        proposal_id: The proposal to publish.
        adapters: Everything outside Fynd this command touches, and the
            database connection it writes through.

    Returns:
        The files the host wrote.

    Raises:
        PublishRefused: If the proposal does not exist, or if a quote it cites
            has no plain summary. Nothing is written, so the proposal stays
            queued.
    """
    connection = adapters.connection

    found = connection.execute(
        "SELECT 1 FROM proposals WHERE id = %s", (proposal_id,)
    ).fetchone()
    if found is None:
        raise PublishRefused(f"There is no proposal with the id {proposal_id}.")
    cited = connection.execute(
        "SELECT q.plain_summary FROM proposal_quotes pq "
        "JOIN quotes q ON q.id = pq.quote_id WHERE pq.proposal_id = %s",
        (proposal_id,),
    ).fetchall()

    # The refusal comes before any write. An empty summary on a live page
    # would break the one promise the catalog makes to a reader who does not
    # read papers, so the proposal waits in the queue instead.
    for (plain_summary,) in cited:
        if plain_summary is None or not plain_summary.strip():
            raise PublishRefused(
                f"Proposal {proposal_id} cites a quote with no plain summary."
            )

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
