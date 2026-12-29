"""The launch rows, written twice, and the names that are taken back out.

The promise is that the command can be run again without changing anything,
because a seed query that switched itself off must stay off. The second
promise is that a research domain the list no longer holds leaves the table,
unless an idea is still standing on it.
"""

import pytest

from fynd import stubs
from fynd.domains import OTHER, RESEARCH_DOMAINS
from fynd.pipeline import discover
from fynd.seed import (
    LAUNCH_DOMAINS,
    LAUNCH_QUERIES,
    SOURCE,
    ResearchDomainInUse,
    seed,
)

# The name the 25 December entry took off the list, which is the row this file
# proves gets deleted. arXiv calls stat.AP "Applications", so no paper filed
# under it was ever about time.
SHELF_TAKEN_OFF_THE_LIST = "time series and forecasting"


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


def test_every_launch_field_carries_one_sentence_saying_what_it_means(rolled_back):
    # A run refuses before it spends anything when its field has none, so the
    # three launch fields each need theirs from the first seed. (issue 66)
    seed(rolled_back)

    assert rolled_back.execute(
        "SELECT problem_domain, version FROM field_meanings "
        "ORDER BY problem_domain"
    ).fetchall() == sorted((name, 1) for name in LAUNCH_DOMAINS)


def test_a_reworded_field_sentence_is_not_written_over_the_one_stored(rolled_back):
    # Every stored answer was given against one wording, so an edit in place
    # would leave them answering a question nobody asked. A new wording is the
    # next version instead.
    seed(rolled_back)
    rolled_back.execute(
        "UPDATE field_meanings SET meaning = 'the owner reworded this' "
        "WHERE problem_domain = 'energy' AND version = 1"
    )

    seed(rolled_back)

    assert rolled_back.execute(
        "SELECT meaning FROM field_meanings "
        "WHERE problem_domain = 'energy' AND version = 1"
    ).fetchone() == ("the owner reworded this",)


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


def test_a_research_domain_off_the_list_is_deleted(rolled_back):
    # The failure this catches: a filter button on the site leading to a page
    # with no ideas, because nothing can produce the name any more.
    seed(rolled_back)
    rolled_back.execute(
        "INSERT INTO research_domains (name) VALUES (%s) "
        "ON CONFLICT (name) DO NOTHING",
        (SHELF_TAKEN_OFF_THE_LIST,),
    )

    seed(rolled_back)

    assert rolled_back.execute(
        "SELECT count(*) FROM research_domains WHERE name = %s",
        (SHELF_TAKEN_OFF_THE_LIST,),
    ).fetchone() == (0,)


def test_a_research_domain_an_idea_stands_on_is_not_deleted(
    seeded, bookkeeping, tmp_path
):
    # The foreign key stops the delete on its own. What it cannot say is which
    # ideas have to move first, which is the whole point of the refusal.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    seeded.execute(
        "INSERT INTO research_domains (name) VALUES (%s) "
        "ON CONFLICT (name) DO NOTHING",
        (SHELF_TAKEN_OFF_THE_LIST,),
    )
    seeded.execute(
        "UPDATE proposals SET research_domain = %s WHERE id = %s",
        (SHELF_TAKEN_OFF_THE_LIST, proposal_id),
    )

    with pytest.raises(ResearchDomainInUse) as refused:
        seed(seeded)

    assert proposal_id in str(refused.value)
    assert SHELF_TAKEN_OFF_THE_LIST in str(refused.value)
