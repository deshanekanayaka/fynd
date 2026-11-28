"""The fynd command line interface."""

import argparse
import os
import pathlib
import sys

import psycopg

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


def database_url() -> str:
    """Find the database connection string.

    Returns:
        The connection string.

    Raises:
        ConfigError: If neither source holds one.
    """
    # The environment wins over the file, so a scheduled run can set the
    # variable with no file on disk.
    url = os.environ.get("DATABASE_URL") or read_env_file(
        pathlib.Path(".env")
    ).get("DATABASE_URL")
    if not url:
        raise ConfigError(
            "No DATABASE_URL. Put it in .env or in the environment. "
            "See .env.example."
        )
    return url


def table_names(connection: psycopg.Connection) -> list[str]:
    """List the tables in the public schema, in name order."""
    rows = connection.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'public' ORDER BY table_name"
    ).fetchall()
    return [name for (name,) in rows]


def migrate(args: argparse.Namespace) -> int:
    """Run every migration file against the database, oldest name first.

    Args:
        args: The parsed command line arguments. This command reads none of them.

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
        connection.commit()
        tables = table_names(connection)

    print(f"{len(tables)} tables in the database:")
    for name in tables:
        print(f"  {name}")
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

    args = parser.parse_args(argv)
    # Commands raise, and only this entry point exits, so the review screen can
    # catch the same errors and show them on the page instead.
    try:
        if args.command == "migrate":
            return migrate(args)
        raise ConfigError(f"No such command: {args.command}")
    except ConfigError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
