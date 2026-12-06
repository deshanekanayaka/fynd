"""The rows a new database needs before any run can start.

The three launch problem domains, and the nine seed queries written by hand in
the 6 December entry of docs/system-design/decisions.md. A seed query is one
line of search words for a problem domain, and each one pairs that domain with
a research angle, which is why there are three for each domain.

This is data and not schema, so it is a command and not a migration. A test
database stays empty unless a test asks for these rows, and running the command
twice changes nothing.
"""

import psycopg

# Where the words came from, which the off switch of issue 31 reads later.
SOURCE = "hand, research domain seed"

LAUNCH_DOMAINS = ("healthcare", "agriculture", "energy")

# One line per row of the table in the 6 December entry. The research angle is
# the comment, because domain_queries has no column for it: the angle shaped
# the words and does not need storing beside them. The words are the decision's
# own, spelling included, because they are sent to arXiv and are not prose.
LAUNCH_QUERIES = (
    # healthcare
    ("healthcare", "clinical decision support machine learning limitations"),
    ("healthcare", "retrieval augmented generation clinical notes evaluation"),
    ("healthcare", "machine learning model drift hospital deployment"),
    # agriculture
    ("agriculture", "crop disease detection model generalisation across regions"),
    ("agriculture", "agricultural advisory language model grounding"),
    ("agriculture", "plant disease model on embedded devices limitations"),
    # energy
    ("energy", "household energy forecasting limitations"),
    ("energy", "energy data question answering over documents"),
    ("energy", "load forecasting model retraining in production"),
)


def seed(connection: psycopg.Connection) -> tuple[int, int]:
    """Write the launch domains and their seed queries.

    Args:
        connection: The connection to write through. The caller owns the
            transaction.

    Returns:
        How many domains and how many seed queries the database now holds of
        the launch set. A second run returns the same numbers and writes
        nothing.
    """
    for name in LAUNCH_DOMAINS:
        connection.execute(
            "INSERT INTO problem_domains (name) VALUES (%s) "
            "ON CONFLICT (name) DO NOTHING",
            (name,),
        )
    for problem_domain, query in LAUNCH_QUERIES:
        # DO NOTHING and not an update: a seed query already in the table may
        # have counters on it, or may have switched itself off, and seeding
        # again must not bring a dead query back to life.
        connection.execute(
            "INSERT INTO domain_queries (problem_domain, query, source) "
            "VALUES (%s, %s, %s) ON CONFLICT (problem_domain, query) DO NOTHING",
            (problem_domain, query, SOURCE),
        )
    (domains,) = connection.execute(
        "SELECT count(*) FROM problem_domains WHERE name = ANY(%s)",
        (list(LAUNCH_DOMAINS),),
    ).fetchone()
    (queries,) = connection.execute(
        "SELECT count(*) FROM domain_queries WHERE source = %s", (SOURCE,)
    ).fetchone()
    return domains, queries
