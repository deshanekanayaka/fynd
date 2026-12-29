"""The five paid calls, against a fake client.

The suite never reaches Anthropic and never spends anything. Every test hands
the adapter its own client, which records what it was asked for and answers
with a fixed value.
"""

import dataclasses
import decimal

import pytest

from fynd import models
from fynd.adapters import Gap, Paper, ProposalDraft, Solution

PAPER = (
    "5 Conclusion\n"
    "Generalisation to unseen field conditions remains unexplored."
)


@dataclasses.dataclass
class FakeUsage:
    input_tokens: int
    output_tokens: int


@dataclasses.dataclass
class FakeResponse:
    parsed_output: object | None
    usage: FakeUsage
    stop_reason: str = "end_turn"
    model: str = "claude-haiku-4-5"


class FakeMessages:
    """Answers one parse call and remembers how it was asked."""

    def __init__(self, response: FakeResponse):
        self.response = response
        self.asked: dict = {}

    def parse(self, **asked):
        self.asked = asked
        return self.response


class FakeClient:
    def __init__(self, response: FakeResponse):
        self.messages = FakeMessages(response)


def answering(
    sentences: list[str] | None,
    tokens_in=11000,
    tokens_out=600,
    stop_reason="end_turn",
    served_by="claude-haiku-4-5",
):
    """An adapter whose client answers with these sentences."""
    parsed = None if sentences is None else models.GapSentences(sentences=sentences)
    client = FakeClient(
        FakeResponse(parsed, FakeUsage(tokens_in, tokens_out), stop_reason, served_by)
    )
    return models.AnthropicModels(client=client), client


def test_the_whole_paper_reaches_the_model():
    adapter, client = answering(["Generalisation to unseen field conditions."])
    adapter.find_gap_sentences(PAPER)
    sent = client.messages.asked["messages"][0]["content"]
    assert PAPER in sent
    assert "word for word" in sent


def test_the_cheap_model_is_the_one_asked():
    adapter, client = answering([])
    adapter.find_gap_sentences(PAPER)
    assert client.messages.asked["model"] == "claude-haiku-4-5"


def test_the_answer_comes_back_in_a_fixed_shape():
    adapter, client = answering([])
    adapter.find_gap_sentences(PAPER)
    assert client.messages.asked["output_format"] is models.GapSentences


def test_the_sentences_come_back_as_the_model_wrote_them():
    # Unchecked on purpose. A schema guarantees the shape of an answer and
    # never its truth, so the caller checks the words against the paper.
    adapter, _ = answering(["A sentence this paper does not hold."])
    sentences, _ = adapter.find_gap_sentences(PAPER)
    assert sentences == ["A sentence this paper does not hold."]


def test_a_paper_that_states_no_gap_returns_no_sentences():
    adapter, _ = answering([])
    sentences, cost = adapter.find_gap_sentences(PAPER)
    assert sentences == []
    # The call still cost money, so it is still reported.
    assert cost.cost_gbp > 0


def test_an_answer_that_did_not_arrive_costs_money_and_yields_nothing():
    # What a refusal or a cut-off answer looks like.
    adapter, _ = answering(None)
    sentences, cost = adapter.find_gap_sentences(PAPER)
    assert sentences == []
    assert cost.tokens_in == 11000


def test_the_recorded_model_is_the_one_the_answer_names():
    # Asking for one model and recording another would price the call wrong
    # and hide which model found the sentence.
    adapter, _ = answering([], served_by="claude-haiku-4-5")
    _, cost = adapter.find_gap_sentences(PAPER)
    assert cost.model == "claude-haiku-4-5"


def test_an_answer_from_an_unpriced_model_is_refused():
    # The guard for a key or a provider that served something else. Sonnet is
    # a real model this project does not use at any step, so nothing here
    # holds a price for it.
    adapter, _ = answering([], served_by="claude-sonnet-5")
    with pytest.raises(KeyError):
        adapter.find_gap_sentences(PAPER)


def test_the_cost_is_in_pounds_and_counts_both_directions():
    adapter, _ = answering([], tokens_in=1_000_000, tokens_out=1_000_000)
    _, cost = adapter.find_gap_sentences(PAPER)
    # A million each way is $1.00 in and $5.00 out at this model's prices.
    assert cost.cost_gbp == decimal.Decimal(6) / models.DOLLARS_TO_THE_POUND


def test_the_call_is_timed():
    adapter, _ = answering([])
    _, cost = adapter.find_gap_sentences(PAPER)
    assert cost.duration_ms >= 0


def test_a_model_named_with_its_snapshot_date_is_still_priced():
    # Measured on 21 December, on the first real call this project made. The
    # answer named claude-haiku-4-5-20251001 and the prices are written
    # against claude-haiku-4-5, so the run died on a call already paid for.
    cost = models.cost_of("claude-haiku-4-5-20251001", 1_000_000, 0, 10)
    assert cost.cost_gbp == decimal.Decimal(1) / models.DOLLARS_TO_THE_POUND
    # Recorded exactly as the answer named it, so the row still says which
    # snapshot served the call.
    assert cost.model == "claude-haiku-4-5-20251001"


def test_a_later_model_in_the_same_family_is_not_priced_as_the_old_one():
    # Only a date is dropped. A future claude-opus-5-1 is a model nobody
    # wrote a price for, and charging it at the price of claude-opus-5 would
    # spend money the monthly cap counts wrongly.
    with pytest.raises(KeyError):
        models.cost_of("claude-opus-5-1", 10, 10, 10)


def test_a_model_with_no_price_is_refused_rather_than_guessed():
    # A call whose price nobody wrote down would spend money the monthly cap
    # cannot see, so it fails instead.
    with pytest.raises(KeyError):
        models.cost_of("claude-sonnet-5", 10, 10, 10)


def test_an_answer_that_was_cut_off_is_not_read_as_an_empty_paper():
    # The ceiling being too low is a fault here. Recording it as an empty
    # answer would mark the paper as stating no gap, and the next run would
    # pay for the same cut-off call again.
    adapter, _ = answering(None, stop_reason="max_tokens")
    with pytest.raises(models.TruncatedAnswer):
        adapter.find_gap_sentences(PAPER)


# The writer and the plain summary of issue 11. Both go through one shared
# call, so the tests below prove what each one sends and what it refuses.

GAP = Gap(
    sentence=(
        "Future work should test whether these methods hold on photographs "
        "taken from the air."
    ),
    paper_section="5 Conclusion",
)

LEAFCHECK = Solution(
    name="LeafCheck", url="https://example.org/leafcheck", kind="mobile app"
)

WRITTEN = models.WrittenProposal(
    title="Spot crop disease from drone photographs",
    problem="A large farm cannot inspect every row of plants by hand.",
    how_it_differs="It reads photographs taken from the air.",
    getting_started="Start with a public set of labelled crop photographs.",
)


def writing(
    answer,
    tokens_in=900,
    tokens_out=300,
    stop_reason="end_turn",
    served_by="claude-opus-5",
):
    """An adapter whose client answers the writer or the summary with this."""
    client = FakeClient(
        FakeResponse(answer, FakeUsage(tokens_in, tokens_out), stop_reason, served_by)
    )
    return models.AnthropicModels(client=client), client


def test_the_writer_is_never_asked_for_a_research_domain():
    # The whole of the 14 December decision in one assertion. The domain is
    # read off the paper's arXiv category, so a model that named one could put
    # a word on a filter button that nothing can filter by.
    adapter, client = writing(WRITTEN)
    draft, _ = adapter.write_proposal(GAP, [])
    assert "research_domain" not in client.messages.asked["messages"][0]["content"]
    assert not hasattr(draft, "research_domain")
    assert "research_domain" not in models.WrittenProposal.model_fields


def test_the_gap_sentence_and_its_section_reach_the_writer():
    adapter, client = writing(WRITTEN)
    adapter.write_proposal(GAP, [])
    sent = client.messages.asked["messages"][0]["content"]
    assert GAP.sentence in sent
    assert "5 Conclusion" in sent


def test_the_writer_is_told_in_a_sentence_when_nothing_was_found():
    # Issue 10 is deferred past the launch, so this is every run until it is
    # built. An empty space here reads as a prompt that failed to fill in.
    adapter, client = writing(WRITTEN)
    adapter.write_proposal(GAP, [])
    assert models.NO_SOLUTIONS in client.messages.asked["messages"][0]["content"]


def test_an_existing_solution_reaches_the_writer_with_its_link():
    adapter, client = writing(WRITTEN)
    adapter.write_proposal(GAP, [LEAFCHECK])
    sent = client.messages.asked["messages"][0]["content"]
    assert "LeafCheck" in sent
    assert "https://example.org/leafcheck" in sent
    assert models.NO_SOLUTIONS not in sent


def test_the_strong_model_writes_the_proposal():
    # The one answer a student takes to a supervisor. (3 December)
    adapter, client = writing(WRITTEN)
    adapter.write_proposal(GAP, [])
    assert client.messages.asked["model"] == "claude-opus-5"


def test_the_written_proposal_arrives_in_a_fixed_shape():
    adapter, client = writing(WRITTEN)
    adapter.write_proposal(GAP, [])
    assert client.messages.asked["output_format"] is models.WrittenProposal


def test_the_four_written_fields_reach_the_draft():
    adapter, _ = writing(WRITTEN)
    draft, _ = adapter.write_proposal(GAP, [])
    assert draft.title == "Spot crop disease from drone photographs"
    assert draft.problem.startswith("A large farm")
    assert draft.how_it_differs.startswith("It reads photographs")
    assert draft.getting_started.startswith("Start with a public set")


def test_the_writer_call_is_priced_at_the_strong_model():
    adapter, _ = writing(WRITTEN, tokens_in=1_000_000, tokens_out=1_000_000)
    _, cost = adapter.write_proposal(GAP, [])
    # A million each way is $5.00 in and $25.00 out at this model's prices.
    assert cost.cost_gbp == decimal.Decimal(30) / models.DOLLARS_TO_THE_POUND


def test_a_writer_answer_that_never_arrived_is_a_fault_and_not_a_blank_proposal():
    # The gap step reads nothing parsed as a paper with no gap. There is no
    # such reading here: the quote already passed all four checks, so a
    # proposal with an empty title must never reach the database.
    adapter, _ = writing(None)
    with pytest.raises(models.EmptyAnswer):
        adapter.write_proposal(GAP, [])


def test_a_writer_answer_that_was_cut_off_says_to_raise_the_ceiling():
    adapter, _ = writing(None, stop_reason="max_tokens")
    with pytest.raises(models.TruncatedAnswer):
        adapter.write_proposal(GAP, [])


def test_a_failed_paid_call_still_says_what_it_cost():
    # The money left the account whatever the answer was. An exception with no
    # cost on it would leave the monthly cap of issue 4 short by every refusal
    # and every cut-off answer.
    adapter, _ = writing(None, tokens_in=4000, tokens_out=16000)
    with pytest.raises(models.PaidCallFailed) as failure:
        adapter.write_proposal(GAP, [])
    assert failure.value.cost.tokens_in == 4000
    assert failure.value.cost.tokens_out == 16000
    assert failure.value.cost.cost_gbp > 0


def test_the_summary_is_told_to_add_nothing_of_its_own():
    # G3 of docs/PRD.md. A summary that adds one true but unstated fact is
    # still a failure, so the prompt has to say so.
    adapter, client = writing(
        models.PlainSummary(summary="Nobody has checked photos from above yet."),
        served_by="claude-haiku-4-5",
    )
    adapter.plain_summary(GAP.sentence)
    sent = client.messages.asked["messages"][0]["content"]
    assert GAP.sentence in sent
    assert "Add no fact of your own" in sent


def test_the_cheap_model_writes_the_summary():
    # The simplest work in the pipeline. (3 December)
    adapter, client = writing(
        models.PlainSummary(summary="Nobody has checked photos from above yet."),
        served_by="claude-haiku-4-5",
    )
    summary, cost = adapter.plain_summary(GAP.sentence)
    assert client.messages.asked["model"] == "claude-haiku-4-5"
    assert summary == "Nobody has checked photos from above yet."
    assert cost.model == "claude-haiku-4-5"


def test_a_summary_that_never_arrived_is_a_fault():
    adapter, _ = writing(None, served_by="claude-haiku-4-5")
    with pytest.raises(models.EmptyAnswer):
        adapter.plain_summary(GAP.sentence)


# The field screen of issue 66. It goes through the same shared call as the
# writer, the summary and the judge, so these tests prove only what it is shown
# and what it hands back.

ENERGY = (
    "the energy sector in the real world. Generating, storing, moving or using "
    "electricity, fuel and heat."
)


def screening(is_about: bool, reason: str):
    """An adapter whose client answers the field screen with this."""
    client = FakeClient(
        FakeResponse(
            models.FieldAnswer(is_about=is_about, reason=reason),
            FakeUsage(900, 60),
        )
    )
    return models.AnthropicModels(client=client), client


def test_the_screen_is_shown_the_field_its_meaning_the_title_and_the_abstract():
    # The field's name is Fynd's word and not the authors', so the sentence
    # saying what it means goes in beside it. (27 December)
    paper = dataclasses.replace(
        PAPER_ROW,
        title="Household load forecasting from smart meter readings",
        abstract="We forecast half-hourly demand for 5,000 homes.",
    )
    adapter, client = screening(True, "household electricity demand")

    adapter.is_about_field(paper, "energy", ENERGY)

    sent = client.messages.asked["messages"][0]["content"]
    assert "FIELD: energy" in sent
    assert ENERGY in sent
    assert paper.title in sent
    assert paper.abstract in sent
    # The cheap model, because a title and an abstract are the whole input and
    # this call sits in front of the writer and the judge.
    assert client.messages.asked["model"] == "claude-haiku-4-5"
    assert client.messages.asked["output_format"] is models.FieldAnswer


def test_a_paper_with_no_abstract_is_screened_on_its_title_alone():
    # Every paper stored before migration 009 has none, and an empty line
    # under ABSTRACT reads as a prompt that failed to fill in.
    adapter, client = screening(False, "no abstract was stored to read")

    verdict, cost = adapter.is_about_field(
        dataclasses.replace(PAPER_ROW, abstract=None), "energy", ENERGY
    )

    assert models.NO_ABSTRACT in client.messages.asked["messages"][0]["content"]
    assert verdict.is_about is False
    # The answer and the reason always arrive together, because an answer
    # nobody can read is not evidence.
    assert verdict.reason == "no abstract was stored to read"
    assert cost.cost_gbp > 0


# The judge of issue 12. It goes through the same shared call as the writer and
# the summary, so these tests prove what it is shown, what it refuses, and that
# the score and the reason always arrive together.

PAPER_ROW = Paper(
    source_id="2510.24650v1",
    title="Crop disease detection in three fields",
    authors=("Ada Lovelace",),
    year=2025,
    url="https://arxiv.org/abs/2510.24650v1",
    category="cs.CV",
)

DRAFT = ProposalDraft(
    title="Spot crop disease from drone photographs",
    problem="A large farm cannot inspect every row of plants by hand.",
    how_it_differs="It reads photographs taken from the air.",
    getting_started="Start with a public set of labelled crop photographs.",
)


def judging(answer, stop_reason="end_turn"):
    """An adapter whose client answers the judge with this."""
    client = FakeClient(
        FakeResponse(answer, FakeUsage(1200, 400), stop_reason, "claude-opus-5")
    )
    return models.AnthropicModels(client=client), client


def test_the_quote_and_the_paper_reach_the_judge_beside_the_proposal():
    # The partial-input baseline. Four of the five goals the judge scores
    # against are claims about evidence, so a judge shown the draft alone
    # would be grading how the proposal reads.
    adapter, client = judging(models.JudgedProposal(score=8, reason="the gap is real"))
    adapter.judge(DRAFT, GAP, PAPER_ROW)
    sent = client.messages.asked["messages"][0]["content"]
    assert GAP.sentence in sent
    assert PAPER_ROW.title in sent
    assert PAPER_ROW.url in sent
    assert DRAFT.getting_started in sent


def test_every_band_of_the_scale_is_written_out_for_the_judge():
    # A score out of ten with no rubric is a mood, and nothing could then say
    # whether an 8 this week means what an 8 meant last week.
    adapter, client = judging(models.JudgedProposal(score=8, reason="the gap is real"))
    adapter.judge(DRAFT, GAP, PAPER_ROW)
    sent = client.messages.asked["messages"][0]["content"]
    for band in ["8 to 10:", "6 to 7:", "4 to 5:", "2 to 3:", "0 to 1:"]:
        assert band in sent


def test_the_judge_is_told_not_to_reward_a_longer_answer():
    # Verbosity bias. These four fields are meant to be short, so a rubric
    # with no rule against length would quietly reward padding.
    adapter, client = judging(models.JudgedProposal(score=8, reason="the gap is real"))
    adapter.judge(DRAFT, GAP, PAPER_ROW)
    sent = client.messages.asked["messages"][0]["content"]
    assert "Judge the evidence and not the writing" in sent


def test_the_strong_model_judges_the_proposal():
    # Since the 3 December decision removed the review queue, this score is
    # the only thing between a weak idea and a student reading it.
    adapter, client = judging(models.JudgedProposal(score=8, reason="the gap is real"))
    _, cost = adapter.judge(DRAFT, GAP, PAPER_ROW)
    assert client.messages.asked["model"] == "claude-opus-5"
    assert cost.model == "claude-opus-5"
    assert cost.cost_gbp > 0


def test_the_score_and_the_reason_arrive_together():
    # A rejection with no reason cannot be learned from, so the shape holds
    # both or the answer does not parse at all.
    adapter, _ = judging(
        models.JudgedProposal(
            score=3, reason="the quote names the field the paper is in, not a gap"
        )
    )
    verdict, _ = adapter.judge(DRAFT, GAP, PAPER_ROW)
    assert verdict.score == decimal.Decimal(3)
    assert verdict.reason == "the quote names the field the paper is in, not a gap"
    assert "reason" in models.JudgedProposal.model_fields


def test_a_score_outside_nought_to_ten_is_asked_again_and_still_costs():
    # The failure this catches is a measured one. A numeric bound put in the
    # shape is dropped by the provider and written into the field's
    # description, so eighty comes back parsed and only then fails, inside the
    # call and before its cost can be read. Then the money would be spent with
    # no model_calls row behind it.
    adapter, _ = judging(models.JudgedProposal(score=80, reason="excellent"))
    with pytest.raises(models.EmptyAnswer) as failure:
        adapter.judge(DRAFT, GAP, PAPER_ROW)
    assert "80" in str(failure.value)
    assert failure.value.cost.cost_gbp > 0


def test_a_judge_answer_that_never_arrived_is_asked_again_and_not_scored_zero():
    # A refusal read as a zero would reject a proposal on an answer the judge
    # never gave. The caller asks again, because only it can write the
    # model_calls row for each paid try.
    adapter, _ = judging(None)
    with pytest.raises(models.EmptyAnswer) as failure:
        adapter.judge(DRAFT, GAP, PAPER_ROW)
    assert failure.value.cost.cost_gbp > 0


def test_a_judge_answer_that_was_cut_off_says_to_raise_the_ceiling():
    adapter, _ = judging(None, stop_reason="max_tokens")
    with pytest.raises(models.TruncatedAnswer) as failure:
        adapter.judge(DRAFT, GAP, PAPER_ROW)
    assert "claude-opus-5" in str(failure.value)

