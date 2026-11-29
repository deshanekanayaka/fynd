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
