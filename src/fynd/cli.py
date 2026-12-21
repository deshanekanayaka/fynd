"""The fynd command line interface."""

import argparse
import decimal
import json
import os
import pathlib
import sys

import psycopg

from fynd.pipeline import monthly_cap_gbp, spent_this_month
from fynd.seed import seed

MIGRATIONS = pathlib.Path(__file__).parent / "migrations"


class ConfigError(Exception):
    """Raised when Fynd is missing something it needs in order to run."""


def read_env_file(path: pathlib.Path) -> dict[str, str]:
    """Read the key and value pairs from an environment file.

    Args:
        path: The environment file to read. A missing file gives an empty result.

    Returns:
        A mapping of key to value. Blank lines, comments and lines without an
        "=" are skipped, and surrounding quotes are stripped from each value.
    """
    values = {}
    if not path.exists():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def find_env_file() -> pathlib.Path | None:
    """Look for a .env file here, then in each directory above.

    Returns:
        The first .env file found, or None. Searching upwards means the command
        works from any folder inside the project and not only from its root.
    """
    here = pathlib.Path.cwd()
    for directory in [here, *here.parents]:
        candidate = directory / ".env"
        if candidate.exists():
            return candidate
    return None


def database_url() -> str:
    """Find the database connection string.

    Returns:
        The connection string.

    Raises:
        ConfigError: If neither source holds one.
    """
    # The environment wins over the file, so a scheduled run can set the
    # variable with no file on disk.
    url = os.environ.get("DATABASE_URL")
    env_file = None
    if not url:
        env_file = find_env_file()
        if env_file:
            url = read_env_file(env_file).get("DATABASE_URL")
    if not url:
        looked_in = env_file or f"{pathlib.Path.cwd()}/.env and every folder above"
        raise ConfigError(
            f"No DATABASE_URL. Looked in the environment and in {looked_in}. "
            "Copy .env.example to .env and put your connection string in it."
        )
    return url


def migrate() -> int:
    """Run every migration file against the database, oldest name first.

    Returns:
        The exit code for the process.

    Raises:
        ConfigError: If the migrations folder holds no SQL file.
    """
    files = sorted(MIGRATIONS.glob("*.sql"))
    if not files:
        raise ConfigError(f"No migration files in {MIGRATIONS}.")

    with psycopg.connect(database_url()) as connection:
        for path in files:
            connection.execute(path.read_text())
            print(f"ran {path.name}")
        # Committed before the listing below, so a failure while reporting cannot
        # roll the migration back.
        connection.commit()
        tables = connection.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public' ORDER BY table_name"
        ).fetchall()

    print(f"{len(tables)} tables in the database:")
    for (name,) in tables:
        print(f"  {name}")
    return 0


def seed_launch_rows() -> int:
    """Write the launch domains, the nine seed queries and the research domains.

    Returns:
        The exit code for the process.
    """
    with psycopg.connect(database_url()) as connection:
        domains, queries, research = seed(connection)
        connection.commit()
    print(
        f"{domains} launch domains, {queries} seed queries and "
        f"{research} research domains in the database."
    )
    return 0


# The share of papers each route read, which is the number issue 6 is
# measured by. One query: every paper a route read, grouped by that route,
# with the papers no route could read counted beside them as dropped.
FETCH_RATE = """
SELECT coalesce(full_text_source, 'dropped') AS route, count(*) AS papers
FROM papers
WHERE full_text_source IS NOT NULL OR outcome = 'unreadable'
GROUP BY route
ORDER BY papers DESC, route
"""


def fetch_rate() -> int:
    """Print how many papers each route read, and how many were dropped.

    Returns:
        The exit code for the process.
    """
    with psycopg.connect(database_url()) as connection:
        rows = connection.execute(FETCH_RATE).fetchall()

    if not rows:
        print("No paper has been fetched yet.")
        return 0
    read = sum(papers for route, papers in rows if route != "dropped")
    dropped = sum(papers for route, papers in rows if route == "dropped")
    for route, papers in rows:
        print(f"  {route}: {papers}")
    print(f"{read} of {read + dropped} papers were read.")
    return 0


def monthly_spend() -> int:
    """Print what this month has spent, and what is left of the cap.

    Returns:
        The exit code for the process.
    """
    # Autocommit, because this reads the records of runs, which ride on the
    # connection that commits each statement on its own.
    with psycopg.connect(database_url(), autocommit=True) as connection:
        spent = spent_this_month(connection)

    cap = monthly_cap_gbp()
    left = max(cap - spent, decimal.Decimal(0))
    print(f"{spent:.2f} pounds spent this month, of a cap of {cap:.2f}.")
    if spent >= cap:
        print("The cap is reached, so a run stops before its first paid call.")
    else:
        print(f"{left:.2f} pounds left.")
    return 0


# Every queued proposal, with the evidence a person needs to grade it. One row
# per cited quote, because a proposal cites one today and a merged gap of issue
# 9 will cite several, and one query rather than one per proposal, because every
# round trip to Neon costs about two hundred milliseconds.
#
# Queued and not rejected, because the queue is the pile a person reads. A
# proposal with no score is in it too, and it shows as an empty score.
QUEUED_PROPOSALS = """
SELECT p.id, p.title, p.problem, p.how_it_differs, p.getting_started,
       p.problem_domain, p.research_domain, p.judge_score, p.judge_reason,
       q.sentence, q.plain_summary, pap.title, pap.url, pap.year
FROM proposals p
LEFT JOIN proposal_quotes pq ON pq.proposal_id = p.id
LEFT JOIN quotes q ON q.id = pq.quote_id
LEFT JOIN papers pap ON pap.id = q.paper_id
WHERE p.status = 'queued'
ORDER BY p.judge_score DESC NULLS FIRST, p.id, q.id
"""


def read_queue(connection: psycopg.Connection) -> list[dict]:
    """Read the queued proposals and the quotes each one cites.

    The score comes back as a string rather than a number, because a proposal
    can carry 7.5 and JSON has no exact decimal. An empty score stays empty,
    which is what a proposal the judge would not score looks like.

    Args:
        connection: The open database connection.

    Returns:
        One mapping per proposal, highest score first and the unscored ones
        before them, because those are the ones nothing has judged at all.
    """
    proposals: list[dict] = []
    # The proposal the loop is filling in, so each row of a proposal that
    # cites several quotes adds to one mapping rather than making a new one.
    holding: dict | None = None
    for row in connection.execute(QUEUED_PROPOSALS).fetchall():
        (
            proposal_id,
            title,
            problem,
            differs,
            getting_started,
            problem_domain,
            research_domain,
            judge_score,
            judge_reason,
            sentence,
            plain_summary,
            paper_title,
            paper_url,
            paper_year,
        ) = row
        if holding is None or holding["id"] != proposal_id:
            holding = {
                "id": proposal_id,
                "title": title,
                "problem": problem,
                "how_it_differs": differs,
                "getting_started": getting_started,
                "problem_domain": problem_domain,
                "research_domain": research_domain,
                "judge_score": None if judge_score is None else str(judge_score),
                "judge_reason": judge_reason,
                "quotes": [],
            }
            proposals.append(holding)
        # A proposal with no quote at all would be a bug in the route step,
        # and the LEFT JOIN shows it as an empty list rather than hiding the
        # proposal from the page.
        if sentence is not None:
            holding["quotes"].append(
                {
                    "sentence": sentence,
                    "plain_summary": plain_summary,
                    "paper_title": paper_title,
                    "paper_url": paper_url,
                    "paper_year": paper_year,
                }
            )
    return proposals


def queue() -> int:
    """Print the queued proposals as JSON, for the grading page to read.

    JSON and not a table, because its reader is the page that issue 16 grades
    on, and a person reading the terminal wants the page instead.

    Returns:
        The exit code for the process.
    """
    with psycopg.connect(database_url()) as connection:
        proposals = read_queue(connection)
    print(json.dumps(proposals, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the fynd command.

    Args:
        argv: The arguments to parse, or None to read them from the command line.

    Returns:
        The exit code for the process.
    """
    parser = argparse.ArgumentParser(
        prog="fynd",
        description="Fynd turns gaps in research papers into final-year project ideas.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("migrate", help="create the tables in the database")
    subcommands.add_parser(
        "seed", help="write the launch domains, the seed queries and the research domains"
    )
    subcommands.add_parser(
        "fetch-rate", help="show how many papers each full text route read"
    )
    subcommands.add_parser(
        "spend", help="show what this month has spent against the cap"
    )
    subcommands.add_parser(
        "queue", help="print the queued proposals as JSON, for the grading page"
    )

    args = parser.parse_args(argv)
    # Commands raise, and only this entry point exits, so the review screen can
    # catch the same errors and show them on the page instead.
    try:
        if args.command == "migrate":
            return migrate()
        if args.command == "seed":
            return seed_launch_rows()
        if args.command == "fetch-rate":
            return fetch_rate()
        if args.command == "spend":
            return monthly_spend()
        if args.command == "queue":
            return queue()
        # argparse refuses an unknown command before this line can run.
        return 1
    except (ConfigError, psycopg.Error) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
