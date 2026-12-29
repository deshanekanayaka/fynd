"""The rows a new database needs before any run can start.

The three launch problem domains, the nine seed queries written by hand in the
6 December entry of docs/system-design/decisions.md, one sentence saying what
each of the three fields means, and the research domain list. A seed query is
one line of search words for a problem domain, and each one pairs that domain
with a research angle, which is why there are three for each domain.

The sentence saying what a field means carries a version, because every stored
relevance answer was given against one wording and a reworded sentence is a
different question. (27 December)

The research domain names are not written here. They come from
fynd.domains.RESEARCH_DOMAINS, which is the same table the pipeline maps an
arXiv category through, so the list a proposal can point at and the list the
pipeline can produce are one list. (14 December)

The list is the whole truth, so a name taken off it is taken out of the table
too. "time series and forecasting" left on 25 December, and a row nothing
points at that nothing can produce any more is a filter button leading to an
empty page.

This is data and not schema, so it is a command and not a migration. A test
database stays empty unless a test asks for these rows, and running the command
twice changes nothing.
"""

import psycopg

from fynd.domains import RESEARCH_DOMAINS


class ResearchDomainInUse(Exception):
    """Raised when a name cannot leave the table, because an idea stands on it."""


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


# One sentence per field, saying what the field means, and the version of that
# sentence. The field screen of issue 66 sends it beside the field's name,
# because "energy" is Fynd's word and not the authors': the word alone would be
# answered yes by a paper about the energy of a signal or an energy-based
# model. The energy sentence is the one issue 66 settled, word for word, and
# the other two are written in the same shape.
#
# Version 1 for all three. A reworded sentence goes in as the next version
# rather than over the top of this one, because every stored answer was given
# against one wording and rewording makes those answers stale. (27 December)
LAUNCH_FIELD_MEANINGS = (
    (
        "healthcare",
        1,
        "the care of human health in the real world. Preventing, diagnosing, "
        "treating or managing illness. Hospitals, clinics, patients, "
        "clinicians, medicines, and the records and the devices their care "
        "runs on.",
    ),
    (
        "agriculture",
        1,
        "the growing of food in the real world. Planting, growing, protecting "
        "and harvesting crops, and keeping livestock. Farms, fields, soil, "
        "water, pests and disease, and what a farmer decides to do next.",
    ),
    (
        "energy",
        1,
        "the energy sector in the real world. Generating, storing, moving or "
        "using electricity, fuel and heat. Grids, power stations, batteries, "
        "heating, and what homes, buildings and industry consume.",
    ),
)


def remove_research_domains_off_the_list(connection: psycopg.Connection) -> list[str]:
    """Delete every research domain name the list no longer holds.

    A name the pipeline can no longer produce is a filter button that leads to
    an empty page, so it goes. A name an idea still points at does not go, and
    the refusal names those ideas, because somebody has to move them first.
    proposals.research_domain is a foreign key and would refuse the delete on
    its own; this says which proposals, which the foreign key cannot.
    (25 December)

    Args:
        connection: The connection to write through. The caller owns the
            transaction.

    Returns:
        The names deleted, in the order the table held them. Empty on the
        second run, which is what makes seeding twice change nothing.

    Raises:
        ResearchDomainInUse: If a proposal still carries a name off the list.
            Nothing is deleted, so the database is left as it was found.
    """
    off_the_list = [
        name
        for (name,) in connection.execute(
            "SELECT name FROM research_domains WHERE NOT (name = ANY(%s)) "
            "ORDER BY name",
            (list(RESEARCH_DOMAINS),),
        ).fetchall()
    ]
    # Every name is checked before any row is deleted, so a run that refuses
    # one name has not already taken another one away.
    for name in off_the_list:
        standing_on_it = [
            proposal_id
            for (proposal_id,) in connection.execute(
                "SELECT id FROM proposals WHERE research_domain = %s ORDER BY id",
                (name,),
            ).fetchall()
        ]
        if standing_on_it:
            raise ResearchDomainInUse(
                f"The research domain {name!r} is off the list in "
                f"fynd.domains, and these proposals still point at it: "
                f"{', '.join(standing_on_it)}. Move them to a name the list "
                f"holds, then seed again."
            )
    for name in off_the_list:
        connection.execute(
            "DELETE FROM research_domains WHERE name = %s", (name,)
        )
    return off_the_list


def seed(connection: psycopg.Connection) -> tuple[int, int, int]:
    """Write the launch domains, their queries, their meanings and the
    research domains.

    Args:
        connection: The connection to write through. The caller owns the
            transaction.

    Returns:
        How many problem domains, seed queries and research domains the
        database now holds of the launch set. A second run returns the same
        numbers and writes nothing.

    Raises:
        ResearchDomainInUse: If a research domain off the list still has a
            proposal standing on it. Nothing is deleted in that case, and the
            caller's transaction carries back out whatever was written above.
    """
    for name in RESEARCH_DOMAINS:
        # DO NOTHING for the same reason the queries below use it: a name may
        # already be switched off, and seeding again must not bring it back.
        connection.execute(
            "INSERT INTO research_domains (name) VALUES (%s) "
            "ON CONFLICT (name) DO NOTHING",
            (name,),
        )
    # After the inserts, so the table is brought up to date before it is
    # pruned, and a name that is both added and removed cannot happen.
    remove_research_domains_off_the_list(connection)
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
    for problem_domain, version, meaning in LAUNCH_FIELD_MEANINGS:
        # DO NOTHING and not an update, for the reason the version column
        # exists: a wording already in the table has answers stored against
        # it, and rewriting it in place would leave every one of them
        # answering a question nobody asked.
        connection.execute(
            "INSERT INTO field_meanings (problem_domain, version, meaning) "
            "VALUES (%s, %s, %s) "
            "ON CONFLICT (problem_domain, version) DO NOTHING",
            (problem_domain, version, meaning),
        )
    (domains,) = connection.execute(
        "SELECT count(*) FROM problem_domains WHERE name = ANY(%s)",
        (list(LAUNCH_DOMAINS),),
    ).fetchone()
    (queries,) = connection.execute(
        "SELECT count(*) FROM domain_queries WHERE source = %s", (SOURCE,)
    ).fetchone()
    (research,) = connection.execute(
        "SELECT count(*) FROM research_domains WHERE name = ANY(%s)",
        (list(RESEARCH_DOMAINS),),
    ).fetchone()
    return domains, queries, research
