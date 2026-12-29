"""The promises the field screen keeps around the paid call.

Which wording a run asks with, which stored answer it may reuse, and the
refusal that stops a run with no wording at all. The call itself is not here:
it lives behind the Models seam and fynd.screen makes none.
"""

import pytest

from fynd.adapters import FieldVerdict
from fynd.screen import (
    FieldMeaningMissing,
    newest_meaning,
    record_answer,
    refuse_without_field_meaning,
    stored_answer,
)

FIRST_WORDING = "the energy sector in the real world"
SECOND_WORDING = "the energy sector in the real world, heat included"


def insert_a_field_and_a_paper(connection):
    """Write the field, two wordings of it, and one paper to ask about."""
    # One round trip rather than four, because every round trip to Neon costs
    # about two hundred milliseconds.
    connection.execute(
        f"""
        INSERT INTO problem_domains (name) VALUES ('screen-test-domain');
        INSERT INTO field_meanings (problem_domain, version, meaning)
            VALUES ('screen-test-domain', 1, '{FIRST_WORDING}');
        INSERT INTO field_meanings (problem_domain, version, meaning)
            VALUES ('screen-test-domain', 2, '{SECOND_WORDING}');
        INSERT INTO papers (id, source_id, title, authors, year, url)
            VALUES ('screen-paper', '2610.04456', 'Load forecasting at home',
                    ARRAY['Ada Lovelace'], 2026,
                    'https://arxiv.org/abs/2610.04456');
        """
    )


def test_a_run_asks_with_the_newest_wording_of_the_field(rolled_back):
    # A run that asked with an older wording would store its answer against a
    # sentence nobody uses any more, and every later run would ask again.
    insert_a_field_and_a_paper(rolled_back)

    assert newest_meaning(rolled_back, "screen-test-domain") == (2, SECOND_WORDING)


def test_a_field_nobody_wrote_a_sentence_for_has_no_wording(rolled_back):
    assert newest_meaning(rolled_back, "a-field-nobody-seeded") is None


def test_a_run_refuses_before_it_spends_when_the_field_has_no_meaning(rolled_back):
    # The same shape as the research domain refusal: asked once, before the
    # first paid call, because every paper of the run would otherwise be
    # screened against an empty sentence.
    with pytest.raises(FieldMeaningMissing) as refusal:
        refuse_without_field_meaning(rolled_back, "a-field-nobody-seeded")
    assert "fynd seed" in str(refusal.value)


def test_a_stored_answer_is_read_back_with_the_reason_it_carried(rolled_back):
    insert_a_field_and_a_paper(rolled_back)
    verdict = FieldVerdict(
        is_about=False, reason="the energy of a signal, and not the sector"
    )

    record_answer(
        rolled_back,
        "screen-paper",
        "screen-test-domain",
        2,
        verdict,
        "claude-haiku-4-5",
        "field-v1",
    )

    assert stored_answer(
        rolled_back, "screen-paper", "screen-test-domain", 2, "field-v1"
    ) == verdict


def test_an_answer_is_reused_for_the_same_question_and_no_other(rolled_back):
    # Each of the four is a different question. A no for energy says nothing
    # about healthcare, a reworded sentence is a different question, another
    # paper is another paper, and a reworded prompt is a question the stored
    # answer never heard. The last one is what makes a changed prompt
    # measurable: without it, bumping FIELD_PROMPT_VERSION would still serve
    # every answer the old wording gave. (29 December)
    insert_a_field_and_a_paper(rolled_back)
    record_answer(
        rolled_back,
        "screen-paper",
        "screen-test-domain",
        2,
        FieldVerdict(is_about=True, reason="household electricity demand"),
        "claude-haiku-4-5",
        "field-v1",
    )

    def asked(paper_id, field, version, prompt_version):
        return stored_answer(rolled_back, paper_id, field, version, prompt_version)

    assert asked("screen-paper", "screen-test-domain", 2, "field-v1") is not None
    assert asked("screen-paper", "screen-test-domain", 1, "field-v1") is None
    assert asked("screen-paper", "another-field", 2, "field-v1") is None
    assert asked("another-paper", "screen-test-domain", 2, "field-v1") is None
    assert asked("screen-paper", "screen-test-domain", 2, "field-v2") is None

