"""The fixtures both test files share.

The tests run against a real Postgres, because most of the promises here are
kept by Postgres and not by Fynd. Every test writes inside a transaction that
is rolled back, so the database is left as it was found.
"""

import psycopg
import pytest

from fynd.cli import database_url, main


@pytest.fixture(scope="module")
def migrated():
    """Create the tables, so the tests run on a database that was empty."""
    assert main(["migrate"]) == 0


@pytest.fixture(scope="module")
def connection(migrated):
    with psycopg.connect(database_url()) as open_connection:
        yield open_connection


@pytest.fixture
def rolled_back(connection):
    """A connection whose writes are thrown away when the test ends."""
    try:
        yield connection
    finally:
        connection.rollback()


@pytest.fixture
def seeded(rolled_back):
    """A database holding the rows a run needs before it can start.

    The stub paper search reads the query, and the proposal the stubs write
    points at both domain names, so all three rows have to exist first.
    """
    # One round trip rather than three, because every round trip to Neon costs
    # about two hundred milliseconds.
    rolled_back.execute(
        """
        INSERT INTO problem_domains (name) VALUES ('agriculture');
        INSERT INTO research_domains (name) VALUES ('computer vision');
        INSERT INTO domain_queries (problem_domain, query, source)
            VALUES ('agriculture', 'crop disease detection', 'the test');
        """
    )
    return rolled_back
