"""The fixtures the test files share.

The tests run against a real Postgres, because most of the promises here are
kept by Postgres and not by Fynd. The work of a test is written inside one
outer transaction that is always rolled back. The record of a run is not,
because the pipeline commits it on purpose, so a fixture deletes those rows by
hand after the transaction ends.
"""

import psycopg
import pytest

from fynd.cli import database_url, main
from fynd.domains import RESEARCH_DOMAINS


@pytest.fixture(scope="module")
def migrated():
    """Create the tables, so the tests run on a database that was empty."""
    assert main(["migrate"]) == 0


@pytest.fixture(scope="module")
def connection(migrated):
    with psycopg.connect(database_url()) as open_connection:
        try:
            yield open_connection
        finally:
            # Rolled back before the connection closes, because psycopg
            # commits an open transaction when the with block ends.
            open_connection.rollback()


@pytest.fixture(scope="module")
def bookkeeping(migrated):
    """A second connection that commits each statement on its own.

    The pipeline writes the record of a run through this one, because a record
    written inside the work's transaction is rolled back with the work it
    describes.
    """
    with psycopg.connect(database_url(), autocommit=True) as open_connection:
        yield open_connection


@pytest.fixture
def rolled_back(connection):
    """A connection whose writes are thrown away when the test ends.

    The outer transaction block is what the caller of discover owns in real
    use, and it is what turns each step's own transaction() into a savepoint.
    Without it psycopg treats each step as the outermost block and commits it,
    and then a test leaves its rows in the database.
    """
    with connection.transaction(force_rollback=True):
        yield connection


@pytest.fixture
def seed_rows(bookkeeping):
    """The committed rows a run needs before it can start.

    The stub paper search reads the query, and the proposal the stubs write
    points at both domain names, so all three rows have to exist first. They
    are committed, because the committed discovery_runs row points at the
    problem domain by foreign key, and Postgres cannot see a row that another
    connection has not committed.

    This fixture is set up before the work transaction and torn down after it.
    A delete that ran while the work transaction was still open would wait on
    the lock that transaction holds, and the test would hang.
    """
    # Several statements in one string, so one round trip rather than three.
    # Every round trip to Neon costs about two hundred milliseconds. The names
    # sit in the statement itself, because psycopg refuses to prepare more than
    # one command when it also has to bind a parameter.
    #
    # The whole research domain list goes in, and not just the one name the
    # stub proposal carries, because a test of an unmapped category needs
    # 'other' to exist. DO NOTHING, and no delete in the teardown below: these
    # are the rows `fynd seed` writes, so a database that already holds them
    # keeps them, and one that does not is left with reference data and
    # nothing else.
    research_rows = ", ".join(f"('{name}')" for name in RESEARCH_DOMAINS)
    bookkeeping.execute(
        f"""
        INSERT INTO problem_domains (name) VALUES ('test-domain');
        INSERT INTO research_domains (name) VALUES {research_rows}
            ON CONFLICT (name) DO NOTHING;
        INSERT INTO domain_queries (problem_domain, query, source)
            VALUES ('test-domain', 'crop disease detection', 'the test');
        """
    )
    yield
    # The work rows went with the outer transaction, so the record of the run
    # and these three rows are all that is left. Children first, because every
    # one of them points at a parent.
    bookkeeping.execute(
        """
        DELETE FROM model_calls WHERE discovery_run_id IN
            (SELECT id FROM discovery_runs WHERE problem_domain = 'test-domain');
        DELETE FROM run_steps WHERE discovery_run_id IN
            (SELECT id FROM discovery_runs WHERE problem_domain = 'test-domain');
        DELETE FROM discovery_runs WHERE problem_domain = 'test-domain';
        DELETE FROM domain_queries WHERE problem_domain = 'test-domain';
        DELETE FROM problem_domains WHERE name = 'test-domain';
        """
    )


@pytest.fixture
def seeded(seed_rows, rolled_back):
    """The work connection, with the rows a run needs already committed."""
    return rolled_back
