"""The fynd command line interface."""

import argparse
import dataclasses
import decimal
import json
import os
import pathlib
import sys

import psycopg

from fynd.adapters import for_discovery
from fynd.pipeline import (
    RunRefused,
    discover,
    monthly_cap_gbp,
    spent_this_month,
)
from fynd.publish import (
    ExportFolderHost,
    PublishRefused,
    publish,
    read_site,
    write_export,
)
from fynd.screen import FieldMeaningMissing
from fynd.seed import ResearchDomainInUse, seed

MIGRATIONS = pathlib.Path(__file__).parent / "migrations"

# Where `fynd export` writes, under the project root. It sits inside the web
# app because the build may only read what is under its own folder.
# (28 November)
SITE_UNDER_ROOT = pathlib.Path("web/data/site.json")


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


def model_api_key() -> str:
    """Find the key the four paid calls are charged to.

    The same two places the connection string comes from, and in the same
    order, so one .env file holds everything a real run needs.

    Returns:
        The key.

    Raises:
        ConfigError: If neither source holds one.
    """
    key = os.environ.get("ANTHROPIC_API_KEY")
    env_file = None
    if not key:
        env_file = find_env_file()
        if env_file:
            key = read_env_file(env_file).get("ANTHROPIC_API_KEY")
    if not key:
        looked_in = env_file or f"{pathlib.Path.cwd()}/.env and every folder above"
        raise ConfigError(
            f"No ANTHROPIC_API_KEY. Looked in the environment and in "
            f"{looked_in}. A discovery run makes four paid calls per "
            "proposal, so it cannot start without one."
        )
    return key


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


# Where every answer from an outside service is kept, beside the project.
# A second run then pays nothing to read a paper the first one read, and a
# paper that was read once can be read again with no network at all.
CACHE = pathlib.Path("run-cache")


def discover_run(problem_domain: str) -> int:
    """Run one real discovery for one problem domain, and keep what it finds.

    This is the first command that spends money. Every seam is the real one
    except the two a run never touches, which are the solution search of
    issue 10 and the host of issue 14.

    Args:
        problem_domain: The field to search in. It must already be a row in
            problem_domains, which `fynd seed` writes.

    Returns:
        The exit code for the process.

    Raises:
        ConfigError: If there is no key to pay with.
        RunRefused: If the research domain names were never seeded.
        FieldMeaningMissing: If the field has no sentence saying what it means,
            so no paper could be checked against it.
    """
    key = model_api_key()
    # The work transaction is opened here and not inside the pipeline, which
    # is what turns each step's own transaction() into a savepoint, and it is
    # what throws the whole run away if a step dies. The record of the run
    # rides on the other connection, which commits each statement on its own,
    # and survives that.
    with (
        psycopg.connect(database_url()) as connection,
        psycopg.connect(database_url(), autocommit=True) as bookkeeping,
        connection.transaction(),
    ):
        summary = discover(
            problem_domain,
            for_discovery(connection, bookkeeping, CACHE, model_api_key=key),
        )

    print(f"run {summary.run_id}: {summary.status}")
    for name, count in summary.step_counts.items():
        if count:
            print(f"  {name}: {count}")
    kept = summary.step_counts["proposals"] - summary.step_counts["rejected"]
    papers = summary.step_counts["papers_with_ideas"]
    print(
        f"{kept} ideas are queued and {summary.step_counts['rejected']} were "
        "rejected. Read the queued ones with `fynd queue`."
    )
    # How many papers those ideas came from, because on 25 December four of
    # them came from one paper and the summary said nothing about it.
    print(
        f"The {kept} queued {'idea' if kept == 1 else 'ideas'} came from "
        f"{papers} {'paper' if papers == 1 else 'papers'}."
    )
    print(f"{summary.spent_this_month_gbp:.4f} pounds spent this month so far.")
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


# The exam of issue 66, under the project root. It holds the pooled papers the
# query shapes returned, with the owner's own label beside each one. A pool and
# not one query's results, because a paper a query never returned cannot be
# counted as missed from inside that query's own list. (27 December)
FIELD_SCREEN_EXAM_UNDER_ROOT = pathlib.Path(
    "eval/golden/field-screen-2026-12-29.json"
)

# What the screen answered for one field, under one wording of it. Joined on
# the arXiv id, because the exam file names a paper the way the search service
# does and a relevance row names it the way the catalog does.
#
# The fallback, and not the first place to look. The exam file carries the
# screen's own answer beside each label, because the file is the frozen record
# of one measurement: the prompt, the wording, the labels and the answers
# together. Reading the answers out of the database instead would mean the
# command could only report on papers some run happened to touch, and a
# reworded prompt could not be scored at all until a run went out and bought
# new answers for it. (29 December)
SCREEN_ANSWERS = """
SELECT papers.source_id, paper_field_relevance.is_about
FROM paper_field_relevance
JOIN papers ON papers.id = paper_field_relevance.paper_id
WHERE paper_field_relevance.problem_domain = %s
  AND paper_field_relevance.meaning_version = %s
"""


def exam_report(exam: dict, answers: dict[str, bool]) -> dict[str, dict]:
    """Count the two kinds of error for each query shape in the exam.

    The second count is the one that decides it. A paper about electricity load
    forecasting may never write the word energy, so a shape that never offered
    it hides it from its own numbers, and only the pool can show it.

    Args:
        exam: The exam file, already read.
        answers: What the screen said about each paper, by arXiv id. A paper
            nothing has screened yet is not in it.

    Returns:
        One mapping per shape, in the order the queries name them, holding how
        many papers the shape offered, the off-topic papers it offered that
        the screen passed, the labelled papers it never offered at all, and
        the off-topic papers it offered that nothing has screened yet.
    """
    report: dict[str, dict] = {}
    for query in exam["queries"]:
        report.setdefault(
            query["shape"],
            {
                "queries": [],
                "offered": 0,
                "passed": [],
                "never_offered": [],
                "unscreened": 0,
            },
        )["queries"].append(query["name"])
    about = [
        candidate
        for candidate in exam["candidates"]
        if candidate["label"] == "yes"
    ]
    for shape, counts in report.items():
        offered_by_the_shape = {
            candidate["source_id"]
            for candidate in exam["candidates"]
            if set(candidate["offered_by"]) & set(counts["queries"])
        }
        counts["offered"] = len(offered_by_the_shape)
        counts["never_offered"] = sorted(
            candidate["source_id"]
            for candidate in about
            if candidate["source_id"] not in offered_by_the_shape
        )
        for candidate in exam["candidates"]:
            if candidate["label"] != "no":
                continue
            if candidate["source_id"] not in offered_by_the_shape:
                continue
            if candidate["source_id"] not in answers:
                counts["unscreened"] += 1
            elif answers[candidate["source_id"]]:
                counts["passed"].append(candidate["source_id"])
    return report


def screen_exam(path: pathlib.Path | None) -> int:
    """Print what each query shape of the exam got wrong, and in which way.

    Args:
        path: The exam file, or None for the one under the project root.

    Returns:
        The exit code for the process.

    Raises:
        ConfigError: If any label in the file is still empty, or holds anything
            but "yes" or "no". An exam of part of a pool is a guess: a paper
            with no label falls out of both counts, and the report would print
            the whole pool's size beside errors counted from a handful of it.
    """
    if path is None:
        path = project_root() / FIELD_SCREEN_EXAM_UNDER_ROOT
    exam = json.loads(path.read_text())
    unlabelled = [
        candidate["source_id"]
        for candidate in exam["candidates"]
        if candidate["label"] not in ("yes", "no")
    ]
    if unlabelled:
        raise ConfigError(
            f"{len(unlabelled)} of {len(exam['candidates'])} candidates in "
            f"{path} carry no label, starting with {unlabelled[0]}. Write "
            '"yes" or "no" into the label of every one of them by hand, '
            "reading the title and the abstract, and run this again. A paper "
            "with no label is counted by neither number below, so a part "
            "labelled pool reads as a clean sheet."
        )
    answers = {
        candidate["source_id"]: candidate["screen_said"]
        for candidate in exam["candidates"]
        if candidate.get("screen_said") is not None
    }
    if not answers:
        with psycopg.connect(database_url()) as connection:
            answers = dict(
                connection.execute(
                    SCREEN_ANSWERS, (exam["field"], exam["field_meaning_version"])
                ).fetchall()
            )

    print(
        f"{exam['papers_offered']} papers pooled for {exam['field']}, under "
        f"wording {exam['field_meaning_version']} of what that field means."
    )
    for shape, counts in exam_report(exam, answers).items():
        print(f"{shape} ({', '.join(counts['queries'])}):")
        print(f"  papers offered: {counts['offered']}")
        print(f"  off-topic papers that passed the screen: {len(counts['passed'])}")
        for source_id in counts["passed"]:
            print(f"    {source_id}")
        print(
            f"  papers labelled {exam['field']} that it never offered: "
            f"{len(counts['never_offered'])}"
        )
        for source_id in counts["never_offered"]:
            print(f"    {source_id}")
        # Said out loud, because an off-topic paper nothing has screened is
        # not an off-topic paper the screen caught.
        print(
            f"  off-topic papers it offered that nothing has screened yet: "
            f"{counts['unscreened']}"
        )
    return 0


def project_root() -> pathlib.Path:
    """Find the folder that holds pyproject.toml, here or above.

    Returns:
        The project root.

    Raises:
        ConfigError: If no folder here or above holds a pyproject.toml. Only
            a checkout has one, and `fynd export` writes into the web app
            beside it.
    """
    here = pathlib.Path.cwd()
    for directory in [here, *here.parents]:
        if (directory / "pyproject.toml").exists():
            return directory
    raise ConfigError(
        f"There is no pyproject.toml in {here} or above it, so fynd cannot "
        "find the project. Run this from inside a checkout, or name the file "
        "to write."
    )


def export_site(path: pathlib.Path | None) -> int:
    """Write every published idea to the JSON file the pages are built from.

    Args:
        path: Where the file goes, or None for web/data/site.json under the
            project root. The default is worked out here and not by argparse,
            because `cd web && fynd export` would otherwise write
            web/web/data/site.json and the build would keep reading the old
            file with nothing saying so.

    Returns:
        The exit code for the process.
    """
    if path is None:
        path = project_root() / SITE_UNDER_ROOT
    with psycopg.connect(database_url()) as connection:
        site = read_site(connection)
    written = write_export(site, path)
    print(
        f"{len(site.proposals)} published ideas in {len(site.domains)} fields, "
        f"written to {written}"
    )
    return 0


def publish_idea(proposal_id: str, path: pathlib.Path | None) -> int:
    """Put one queued idea on the public site, and rewrite the export file.

    The owner runs this by hand for every idea until issue 22 lets the judge
    score do it alone. (3 December)

    Args:
        proposal_id: The idea to publish, as `fynd queue` prints it.
        path: Where the export file goes, or None for the default under the
            project root, which is the same default `fynd export` uses.

    Returns:
        The exit code for the process.

    Raises:
        PublishRefused: If the idea does not exist, was rejected, carries no
            score, or cites a quote with no plain summary. Nothing is
            written and the idea stays queued.
    """
    if path is None:
        path = project_root() / SITE_UNDER_ROOT
    # The same two connections a run uses, because publish writes through the
    # work connection and the bundle carries both. The paid seams in the
    # bundle are never touched here.
    with (
        psycopg.connect(database_url()) as connection,
        psycopg.connect(database_url(), autocommit=True) as bookkeeping,
        connection.transaction(),
    ):
        adapters = dataclasses.replace(
            for_discovery(connection, bookkeeping, CACHE, model_api_key=None),
            host=ExportFolderHost(path),
        )
        written = publish(proposal_id, adapters)
    for file in written:
        print(f"published {proposal_id}, and wrote {file}")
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
    publishing = subcommands.add_parser(
        "publish", help="put one queued idea on the public site"
    )
    publishing.add_argument(
        "proposal_id", help="the idea to publish, as `fynd queue` prints it"
    )
    publishing.add_argument(
        "--path",
        type=pathlib.Path,
        default=None,
        help="where to write the export file, instead of the default",
    )

    exporting = subcommands.add_parser(
        "export", help="write every published idea to the JSON file the pages read"
    )
    exporting.add_argument(
        "path",
        nargs="?",
        type=pathlib.Path,
        default=None,
        help=f"where the file goes, {SITE_UNDER_ROOT} under the project root "
        "by default",
    )
    exam = subcommands.add_parser(
        "screen-exam",
        help="score each query shape against the papers the owner labelled",
    )
    exam.add_argument(
        "path",
        nargs="?",
        type=pathlib.Path,
        default=None,
        help=f"the exam file, {FIELD_SCREEN_EXAM_UNDER_ROOT} under the "
        "project root by default",
    )
    discovering = subcommands.add_parser(
        "discover", help="run one real discovery, which spends money"
    )
    discovering.add_argument(
        "problem_domain", help="the field to search in, for example agriculture"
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
        if args.command == "publish":
            return publish_idea(args.proposal_id, args.path)
        if args.command == "screen-exam":
            return screen_exam(args.path)
        if args.command == "export":
            return export_site(args.path)
        if args.command == "discover":
            return discover_run(args.problem_domain)
        # argparse refuses an unknown command before this line can run.
        return 1
    # PublishRefused reaches here from `export`, which reads every published
    # proposal and refuses the whole file when one of them lost its plain
    # summary. That is a named reason and not a crash, so it leaves by the
    # same door as the others. (24 December)
    # FieldMeaningMissing reaches here from `discover`, which refuses before
    # its first paid call when the field it was given has no sentence saying
    # what it means. It names `fynd seed`, so it is the whole answer and must
    # not arrive as a traceback. (27 December)
    # ResearchDomainInUse reaches here from `seed`, which refuses to delete a
    # research domain an idea still stands on. The message names those ideas,
    # so it is the whole answer and must not arrive as a traceback.
    # (25 December)
    except (
        ConfigError,
        FieldMeaningMissing,
        PublishRefused,
        ResearchDomainInUse,
        RunRefused,
        psycopg.Error,
    ) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
