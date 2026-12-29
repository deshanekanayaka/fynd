"""The fixtures the test files share.

The tests run against a real Postgres, because most of the promises here are
kept by Postgres and not by Fynd. The work of a test is written inside one
outer transaction that is always rolled back. The record of a run is not,
because the pipeline commits it on purpose, so a fixture deletes those rows by
hand after the transaction ends.

They run against a database of their own, named by TEST_DATABASE_URL, and the
suite refuses to start without it. Rolling a test's writes back hides what that
test did and nothing else: on 25 December, publishing the first two real ideas
turned five green tests red, because those tests compared the whole export
against what one test had made. (issue 56)
"""

import os

import psycopg
import pytest

from fynd.cli import database_url, find_env_file, main, read_env_file
from fynd.domains import RESEARCH_DOMAINS

# The setting that keeps the suite away from the published catalog. Its own
# name, and not DATABASE_URL, so that forgetting it stops the run instead of
# quietly pointing every test at the real database.
TEST_DATABASE_SETTING = "TEST_DATABASE_URL"

MISSING_TEST_DATABASE = (
    f"There is no {TEST_DATABASE_SETTING}. The suite creates and deletes rows, "
    f"so it needs a database of its own and will not run against the one the "
    f"catalog is published from. Add {TEST_DATABASE_SETTING} to your .env, and "
    f"see docs/how-to/run-the-tests.md for the one command that makes it."
)

SAME_AS_THE_REAL_DATABASE = (
    f"{TEST_DATABASE_SETTING} and DATABASE_URL are the same address. That is "
    f"the fault this setting exists to remove, because the suite would then "
    f"write to the published catalog."
)


def _setting(name: str) -> str | None:
    """Read one setting from the environment, then from the .env file.

    Args:
        name: The setting to look for.

    Returns:
        Its value, or None when neither source holds one. The environment wins
        over the file, which is the order `fynd.cli.database_url` uses.
    """
    value = os.environ.get(name)
    if value:
        return value
    env_file = find_env_file()
    return read_env_file(env_file).get(name) if env_file else None


def pytest_configure(config: pytest.Config) -> None:
    """Point every connection the suite opens at the test database.

    Setting DATABASE_URL in this process is what does it, because that is the
    one place `fynd.cli.database_url` looks first, so nothing else in the
    codebase has to know a test is running.

    Args:
        config: pytest's own configuration, which is not read here.

    Raises:
        pytest.UsageError: If the test database is missing, or if it is the
            database the catalog is published from.
    """
    test_url = _setting(TEST_DATABASE_SETTING)
    if not test_url:
        raise pytest.UsageError(MISSING_TEST_DATABASE)
    if test_url == _setting("DATABASE_URL"):
        raise pytest.UsageError(SAME_AS_THE_REAL_DATABASE)
    os.environ["DATABASE_URL"] = test_url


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

    The stub paper search reads the query, the proposal the stubs write points
    at both domain names, and the field screen refuses a run whose field has
    no sentence saying what it means, so all four rows have to exist first. They
    are committed, because the committed discovery_runs row points at the
    problem domain by foreign key, and Postgres cannot see a row that another
    connection has not committed.

    The whole research domain list goes in, and not just the one name the stub
    proposal carries, because a test of an unmapped category needs 'other' to
    exist. Those rows are never deleted again: they are what `fynd seed`
    writes, so a database that holds them keeps them and one that does not is
    left with reference data and nothing else.

    This fixture is set up before the work transaction and torn down after it.
    A delete that ran while the work transaction was still open would wait on
    the lock that transaction holds, and the test would hang.
    """
    # Several statements in one string, so one round trip rather than three.
    # Every round trip to Neon costs about two hundred milliseconds. The names
    # sit in the statement itself, because psycopg refuses to prepare more than
    # one command when it also has to bind a parameter.
    research_rows = ", ".join(f"('{name}')" for name in RESEARCH_DOMAINS)
    bookkeeping.execute(
        f"""
        INSERT INTO problem_domains (name) VALUES ('test-domain');
        INSERT INTO research_domains (name) VALUES {research_rows}
            ON CONFLICT (name) DO NOTHING;
        INSERT INTO domain_queries (problem_domain, query, source)
            VALUES ('test-domain', 'crop disease detection', 'the test');
        INSERT INTO field_meanings (problem_domain, version, meaning)
            VALUES ('test-domain', 1, 'the growing of food in the real world');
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
        DELETE FROM paper_field_relevance WHERE problem_domain = 'test-domain';
        DELETE FROM field_meanings WHERE problem_domain = 'test-domain';
        DELETE FROM problem_domains WHERE name = 'test-domain';
        """
    )


@pytest.fixture
def second_field(bookkeeping):
    """A second field with its own query and its own sentence, committed.

    One paper can be found by two fields, and the field screen answers for one
    field at a time, so a test of that needs a field beside 'test-domain'.

    Ask for this before the work connection, so its rows are deleted after the
    work transaction has been rolled back. A delete that ran while that
    transaction was still open would wait on the lock it holds, and the test
    would hang.
    """
    bookkeeping.execute(
        """
        INSERT INTO problem_domains (name) VALUES ('second-field');
        INSERT INTO domain_queries (problem_domain, query, source)
            VALUES ('second-field', 'crop disease detection', 'the test');
        INSERT INTO field_meanings (problem_domain, version, meaning)
            VALUES ('second-field', 1, 'the care of human health in the real world');
        """
    )
    yield "second-field"
    bookkeeping.execute(
        """
        DELETE FROM model_calls WHERE discovery_run_id IN
            (SELECT id FROM discovery_runs WHERE problem_domain = 'second-field');
        DELETE FROM run_steps WHERE discovery_run_id IN
            (SELECT id FROM discovery_runs WHERE problem_domain = 'second-field');
        DELETE FROM discovery_runs WHERE problem_domain = 'second-field';
        DELETE FROM domain_queries WHERE problem_domain = 'second-field';
        DELETE FROM paper_field_relevance WHERE problem_domain = 'second-field';
        DELETE FROM field_meanings WHERE problem_domain = 'second-field';
        DELETE FROM problem_domains WHERE name = 'second-field';
        """
    )


@pytest.fixture
def seeded(seed_rows, rolled_back):
    """The work connection, with the rows a run needs already committed."""
    return rolled_back
