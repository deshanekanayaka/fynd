"""The launch rows, written twice.

The promise is that the command can be run again without changing anything,
because a seed query that switched itself off must stay off.
"""

from fynd.domains import OTHER, RESEARCH_DOMAINS
from fynd.seed import LAUNCH_DOMAINS, LAUNCH_QUERIES, SOURCE, seed


def test_seeding_twice_leaves_one_set_of_rows(rolled_back):
    first = seed(rolled_back)
    second = seed(rolled_back)

    assert first == (
        len(LAUNCH_DOMAINS),
        len(LAUNCH_QUERIES),
        len(RESEARCH_DOMAINS),
    )
    assert second == first


def test_a_query_that_switched_itself_off_stays_off(rolled_back):
    seed(rolled_back)
    problem_domain, query = LAUNCH_QUERIES[0]
    rolled_back.execute(
        "UPDATE domain_queries SET is_active = false, deactivated_at = now() "
        "WHERE problem_domain = %s AND query = %s",
        (problem_domain, query),
    )

    seed(rolled_back)

    assert rolled_back.execute(
        "SELECT is_active FROM domain_queries "
        "WHERE problem_domain = %s AND query = %s",
        (problem_domain, query),
    ).fetchone() == (False,)


def test_every_launch_query_says_where_it_came_from(rolled_back):
    seed(rolled_back)

    (counted,) = rolled_back.execute(
        "SELECT count(*) FROM domain_queries WHERE source = %s", (SOURCE,)
    ).fetchone()
    assert counted == len(LAUNCH_QUERIES)


def test_the_fallback_name_is_a_row_like_any_other(rolled_back):
    # proposals.research_domain is a foreign key, so a proposal whose category
    # nothing maps cannot be stored at all until 'other' is in the table.
    seed(rolled_back)

    assert rolled_back.execute(
        "SELECT count(*) FROM research_domains WHERE name = %s", (OTHER,)
    ).fetchone() == (1,)


def test_a_proposal_can_only_carry_a_name_the_seed_wrote(rolled_back):
    # The failure this catches: the mapping in fynd.domains naming a domain
    # the seed never wrote, which the database would refuse at the route step
    # after two paid calls had already been made.
    seed(rolled_back)

    held = {
        name
        for (name,) in rolled_back.execute(
            "SELECT name FROM research_domains"
        ).fetchall()
    }
    assert set(RESEARCH_DOMAINS) <= held
