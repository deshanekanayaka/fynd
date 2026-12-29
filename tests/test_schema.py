"""The promises the database itself keeps.

These run against a real Postgres, because the promises are enforced by
Postgres and not by Fynd. Every test writes inside a transaction that is rolled
back, so the database is left as it was found.
"""

import psycopg
import pytest

from fynd.cli import main

SCHEMA = """
SELECT table_name, column_name, data_type, is_nullable, is_generated
FROM information_schema.columns WHERE table_schema = 'public'
ORDER BY table_name, column_name
"""

NULLABLE = """
SELECT table_name || '.' || column_name FROM information_schema.columns
WHERE table_schema = 'public' AND is_nullable = 'YES'
ORDER BY 1
"""


def insert_domains_and_run(connection):
    """Insert the three rows every proposal needs before it can exist.

    DO NOTHING on the research domain, because `fynd seed` writes that name on
    every real database since 14 December. A plain insert would then fail on
    the key rather than on the thing each test below is about.
    """
    # One round trip rather than three, because every round trip to Neon costs
    # about two hundred milliseconds.
    connection.execute(
        """
        INSERT INTO problem_domains (name) VALUES ('test-domain');
        INSERT INTO research_domains (name) VALUES ('computer vision')
            ON CONFLICT (name) DO NOTHING;
        INSERT INTO discovery_runs (id, problem_domain, status)
            VALUES ('r1', 'test-domain', 'running');
        """
    )


def insert_proposal(connection, **overrides):
    """Insert one complete proposal, with any column replaced by a keyword."""
    row = {
        "id": "p1",
        "title": "Spot rotten crops from drone photos",
        "problem": "A large farm cannot inspect every row by hand.",
        "how_it_differs": "It works on photos taken from above.",
        "getting_started": "Start with a public crop photo set.",
        "problem_domain": "test-domain",
        "research_domain": "computer vision",
        "judge_score": 8,
        "judge_reason": "the quote states the gap and how it differs is concrete",
        "discovery_run_id": "r1",
    }
    row.update(overrides)
    connection.execute(
        """
        INSERT INTO proposals (
            id, title, problem, how_it_differs, getting_started,
            problem_domain, research_domain, judge_score, judge_reason,
            discovery_run_id
        ) VALUES (
            %(id)s, %(title)s, %(problem)s, %(how_it_differs)s,
            %(getting_started)s, %(problem_domain)s, %(research_domain)s,
            %(judge_score)s, %(judge_reason)s, %(discovery_run_id)s
        )
        """,
        row,
    )


def test_running_the_migration_twice_changes_nothing(connection):
    # The migrated fixture already ran it once, so this is the second run.
    before = connection.execute(SCHEMA).fetchall()
    assert main(["migrate"]) == 0
    assert connection.execute(SCHEMA).fetchall() == before


def test_exactly_twenty_one_columns_accept_null(connection):
    assert [name for (name,) in connection.execute(NULLABLE).fetchall()] == [
        "decisions.reason",
        "discovery_runs.failure_reason",
        "discovery_runs.finished_at",
        "domain_queries.deactivated_at",
        # Migration 009. Empty for every paper stored before that file ran,
        # and for a source that sends no abstract. The field screen then asks
        # about the title alone.
        "papers.abstract",
        # Migration 007. Empty for a paper from a source that publishes no
        # taxonomy of its own, and for every row written before that file ran.
        "papers.category",
        "papers.full_text_source",
        "papers.retry_after",
        # The two of migration 008. judge_reason is empty for a rejected
        # proposal, because the judge's words go in reject_reason there, and
        # for one the judge gave no number to. judge_score is empty only for
        # that second case, and the publish step is what refuses it.
        "proposals.judge_reason",
        "proposals.judge_score",
        "proposals.last_verified_at",
        "proposals.published_at",
        "proposals.reject_reason",
        # The four of migration 005. The step writes every one of them, and
        # they accept null because ADD COLUMN NOT NULL refuses a table that
        # already holds rows.
        "quotes.char_start",
        "quotes.model",
        "quotes.paper_section",
        "quotes.plain_summary",
        "quotes.prompt_version",
        "quotes.source_copy",
        # A step that acts on no single paper, for example the search.
        "run_steps.paper_id",
        # A step that runs no seed query, for example the judge.
        "run_steps.query",
    ]


def insert_a_field_and_a_paper_to_screen(connection):
    """Write one field with one wording of it, and one paper to ask about."""
    connection.execute(
        """
        INSERT INTO problem_domains (name) VALUES ('test-domain'), ('other-domain');
        INSERT INTO field_meanings (problem_domain, version, meaning)
            VALUES ('test-domain', 1, 'the energy sector in the real world'),
                   ('other-domain', 1, 'the care of human health');
        INSERT INTO papers (id, source_id, title, authors, year, url)
            VALUES ('pap1', 'S1', 'A paper', '{Ada}', 2025, 'https://example.org');
        """
    )


def answer(connection, **overrides):
    """Store one relevance answer, with any column replaced by a keyword."""
    row = {
        "paper_id": "pap1",
        "problem_domain": "test-domain",
        "meaning_version": 1,
        "is_about": False,
        "reason": "the word energy is named once as a possible application",
        "model": "claude-haiku-4-5",
        "prompt_version": "field-v1",
    }
    row.update(overrides)
    connection.execute(
        """
        INSERT INTO paper_field_relevance (
            paper_id, problem_domain, meaning_version, is_about, reason,
            model, prompt_version
        ) VALUES (
            %(paper_id)s, %(problem_domain)s, %(meaning_version)s,
            %(is_about)s, %(reason)s, %(model)s, %(prompt_version)s
        )
        """,
        row,
    )


def test_one_paper_carries_one_answer_per_field_and_per_wording(rolled_back):
    # The 27 December decision in the key: a paper that is not about energy
    # may be about healthcare, and a reworded sentence is a different
    # question. One flag on the paper row would have thrown both away.
    insert_a_field_and_a_paper_to_screen(rolled_back)
    answer(rolled_back)
    answer(rolled_back, problem_domain="other-domain", is_about=True)

    rolled_back.execute(
        "INSERT INTO field_meanings (problem_domain, version, meaning) "
        "VALUES ('test-domain', 2, 'the energy sector, heat included')"
    )
    answer(rolled_back, meaning_version=2, is_about=True)

    assert rolled_back.execute(
        "SELECT count(*) FROM paper_field_relevance WHERE paper_id = 'pap1'"
    ).fetchone() == (3,)

    # The same question twice is one row, so a second run cannot store a
    # second answer to it.
    with pytest.raises(psycopg.errors.UniqueViolation):
        answer(rolled_back)


def test_an_answer_cannot_be_stored_without_a_reason(rolled_back):
    # An answer nobody can read is not evidence, and the exam of issue 66
    # grades the reasons as well as the answers.
    insert_a_field_and_a_paper_to_screen(rolled_back)
    with pytest.raises(psycopg.errors.NotNullViolation):
        answer(rolled_back, reason=None)


def test_an_answer_cannot_point_at_a_wording_nobody_wrote(rolled_back):
    # The version is the whole reason an answer can be reused at all, so an
    # answer against a sentence the database does not hold is refused.
    insert_a_field_and_a_paper_to_screen(rolled_back)
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        answer(rolled_back, meaning_version=9)


def test_a_research_domain_is_refused_in_the_problem_slot(rolled_back):
    insert_domains_and_run(rolled_back)
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        insert_proposal(rolled_back, problem_domain="computer vision")


def test_the_database_works_out_which_pile_a_proposal_is_in(rolled_back):
    insert_domains_and_run(rolled_back)
    insert_proposal(rolled_back)
    pile = "SELECT status FROM proposals WHERE id = 'p1'"
    assert rolled_back.execute(pile).fetchone() == ("queued",)

    rolled_back.execute("UPDATE proposals SET published_at = now() WHERE id = 'p1'")
    assert rolled_back.execute(pile).fetchone() == ("published",)

    with pytest.raises(psycopg.errors.CheckViolation):
        rolled_back.execute("UPDATE proposals SET reject_reason = 'weak' WHERE id = 'p1'")


def test_a_proposal_the_judge_would_not_score_is_still_stored_and_queued(
    rolled_back,
):
    # The failure this catches is the one migration 008 undid. While the
    # column was required, a judge that answered with no number threw away a
    # proposal the writer had already been paid for.
    insert_domains_and_run(rolled_back)
    insert_proposal(rolled_back, judge_score=None, judge_reason=None)
    assert rolled_back.execute(
        "SELECT judge_score, status FROM proposals WHERE id = 'p1'"
    ).fetchone() == (None, "queued")


def test_a_score_outside_nought_to_ten_is_refused(rolled_back):
    # A parsing slip that read eighty would sort to the top of the review
    # queue, which is why this guard is on the column and not only in the
    # shape the answer arrives in.
    insert_domains_and_run(rolled_back)
    for proposal_id, score in [("p1", 80), ("p2", -1)]:
        with pytest.raises(psycopg.errors.CheckViolation):
            with rolled_back.transaction():
                insert_proposal(rolled_back, id=proposal_id, judge_score=score)


def test_a_paper_cannot_hold_an_invented_outcome(rolled_back):
    rolled_back.execute(
        "INSERT INTO papers (id, source_id, title, authors, year, url) "
        "VALUES ('pap1', 'S1', 'A paper', '{Ada}', 2025, 'https://example.org')"
    )
    assert rolled_back.execute(
        "SELECT outcome FROM papers WHERE id = 'pap1'"
    ).fetchone() == ("pending",)

    with pytest.raises(psycopg.errors.CheckViolation):
        rolled_back.execute("UPDATE papers SET outcome = 'maybe' WHERE id = 'pap1'")


def test_a_rejection_cannot_be_stored_without_a_reason(rolled_back):
    insert_domains_and_run(rolled_back)
    insert_proposal(rolled_back)
    reject = (
        "INSERT INTO decisions (id, proposal_id, action, reason) "
        "VALUES (%s, 'p1', 'reject', %s)"
    )

    # Each refusal aborts the transaction, so each one runs in its own savepoint
    # and the connection stays usable for the next statement.
    for decision_id, reason in [("d1", None), ("d2", "   ")]:
        with pytest.raises(psycopg.errors.CheckViolation):
            with rolled_back.transaction():
                rolled_back.execute(reject, (decision_id, reason))

    # An approve carries no reason, and that is allowed.
    rolled_back.execute(
        "INSERT INTO decisions (id, proposal_id, action) VALUES ('d3', 'p1', 'approve')"
    )


def test_a_failed_run_records_why_it_failed(rolled_back):
    insert_domains_and_run(rolled_back)
    rolled_back.execute(
        "UPDATE discovery_runs SET status = 'failed', "
        "failure_reason = 'no such research domain' WHERE id = 'r1'"
    )
    assert rolled_back.execute(
        "SELECT failure_reason FROM discovery_runs WHERE id = 'r1'"
    ).fetchone() == ("no such research domain",)


def test_a_finished_run_cannot_hold_a_failure_reason(rolled_back):
    insert_domains_and_run(rolled_back)
    rolled_back.execute("UPDATE discovery_runs SET status = 'finished' WHERE id = 'r1'")
    with pytest.raises(psycopg.errors.CheckViolation):
        rolled_back.execute(
            "UPDATE discovery_runs SET failure_reason = 'ran out' WHERE id = 'r1'"
        )
