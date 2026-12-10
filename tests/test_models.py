"""The paid call that finds gap sentences, against a fake client.

The suite never reaches Anthropic and never spends anything. Every test hands
the adapter its own client, which records what it was asked for and answers
with a fixed value.
"""

import dataclasses
import decimal

import pytest

from fynd import models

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
    parsed_output: models.GapSentences | None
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
    # The guard for a key or a provider that served something else.
    adapter, _ = answering([], served_by="claude-opus-5")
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


def test_a_model_with_no_price_is_refused_rather_than_guessed():
    # A call whose price nobody wrote down would spend money the monthly cap
    # cannot see, so it fails instead.
    with pytest.raises(KeyError):
        models.cost_of("claude-opus-5", 10, 10, 10)


def test_an_answer_that_was_cut_off_is_not_read_as_an_empty_paper():
    # The ceiling being too low is a fault here. Recording it as an empty
    # answer would mark the paper as stating no gap, and the next run would
    # pay for the same cut-off call again.
    adapter, _ = answering(None, stop_reason="max_tokens")
    with pytest.raises(models.TruncatedAnswer):
        adapter.find_gap_sentences(PAPER)


def test_the_three_later_calls_say_which_ticket_owns_them():
    adapter, _ = answering([])
    for call in (
        lambda: adapter.write_proposal(None, []),
        lambda: adapter.plain_summary("x"),
        lambda: adapter.judge(None),
    ):
        with pytest.raises(NotImplementedError):
            call()
