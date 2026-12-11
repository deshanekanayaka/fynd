"""The paid calls, and what each one costs.

One class stands behind the Models seam. This ticket fills in the gap
sentences, and the writer, the summary and the judge belong to the tickets
that use them.

Every answer arrives in a fixed shape, so nothing here reads English to find
out what a model said. A shape is all it guarantees, which is why the
sentences are checked against the paper by fynd.quotes afterwards.

A cost is reported and never written. This module has no database, so the
pipeline writes the model_calls row.
"""

import decimal
import os
import time

import anthropic
import pydantic

from fynd.adapters import Gap, ModelCost, ProposalDraft, Solution

# Settled on 3 December against measured runs. On one 5,445 word paper this
# model returned nine gap sentences for $0.017, where the strong model
# returned thirty eight for $0.249, and one gap sentence per paper is enough.
GAP_MODEL = "claude-haiku-4-5"

# Dollars per million tokens, input then output, from Anthropic's pricing page
# on 10 December 2026.
PRICES = {
    GAP_MODEL: (decimal.Decimal("1.00"), decimal.Decimal("5.00")),
}

# Dollars to the pound, taken on 3 December 2026. The cap of issue 4 is in
# pounds and providers price in dollars, and the cap is the promise a person
# made. A stale rate moves the cap a little and hides nothing, because every
# row keeps its tokens as well as its money.
DOLLARS_TO_THE_POUND = decimal.Decimal("1.26")

# The name of the prompt below, stored on every quote it produces. Change the
# prompt, change this, and the two sets of quotes stay comparable with one
# query. (10 December)
GAP_PROMPT_VERSION = "gap-v1"

# The question every paper is read with. It asks for the words only, because
# the section is worked out from where the sentence was found.
GAP_PROMPT = (
    "Below is the full text of one research paper. Find every sentence where "
    "the authors say what is still missing, unsolved, or a limitation of "
    "their own work or of the field.\n\n"
    "Copy each sentence exactly as it appears, word for word, with no "
    "paraphrasing, no shortening and no edits of any kind. A sentence that is "
    "reworded is useless, because a reader will open the paper and look for "
    "it.\n\n"
    "If the paper states no such sentence, return an empty list rather than "
    "inventing one.\n\n"
    "PAPER:\n{paper}"
)

# Room for several times the largest answer measured, which was thirty eight
# sentences. A ceiling, not a target.
MOST_ANSWER_TOKENS = 8000


class TruncatedAnswer(Exception):
    """An answer that ran past its ceiling, so some of it never arrived."""


class GapSentences(pydantic.BaseModel):
    """The shape every answer to GAP_PROMPT has to arrive in."""

    sentences: list[str]


def cost_of(model: str, tokens_in: int, tokens_out: int, duration_ms: int) -> ModelCost:
    """Work out what one call cost, in pounds.

    Args:
        model: The model that served the call, as the answer named it.
        tokens_in: Tokens the call sent.
        tokens_out: Tokens the call received.
        duration_ms: How long the call took.

    Returns:
        The facts of one model_calls row.

    Raises:
        KeyError: If that model has no price here. Failing is right, because a
            call with no price spends money the monthly cap cannot see.
    """
    input_price, output_price = PRICES[model]
    dollars = (
        decimal.Decimal(tokens_in) * input_price
        + decimal.Decimal(tokens_out) * output_price
    ) / decimal.Decimal(1_000_000)
    return ModelCost(
        model=model,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        cost_gbp=dollars / DOLLARS_TO_THE_POUND,
        duration_ms=duration_ms,
    )


class AnthropicModels:
    """The paid calls, served by Anthropic's own models."""

    gap_prompt_version = GAP_PROMPT_VERSION

    def __init__(self, client: anthropic.Anthropic | None = None):
        """
        Args:
            client: What makes the calls. A test hands in its own, so the
                suite stays offline and spends nothing.
        """
        self.client = client or anthropic.Anthropic(
            api_key=os.environ.get("ANTHROPIC_API_KEY")
        )

    def find_gap_sentences(self, paper: str) -> tuple[list[str], ModelCost]:
        """Pull the gap sentences out of one paper.

        The whole paper goes in one call. The longest paper is about 16,000
        tokens and this model holds 200,000. (10 December)

        Args:
            paper: The words of the paper, headings included.

        Returns:
            The sentences the model says it copied, and what the call cost.
            Nothing is checked against the paper here. The caller does that.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            KeyError: If the answer came from a model with no price here.
        """
        started = time.monotonic()
        response = self.client.messages.parse(
            model=GAP_MODEL,
            max_tokens=MOST_ANSWER_TOKENS,
            messages=[{"role": "user", "content": GAP_PROMPT.format(paper=paper)}],
            output_format=GapSentences,
        )
        duration_ms = int((time.monotonic() - started) * 1000)
        # The model the answer names, and not the one that was asked for. A
        # provider that served something else would otherwise be recorded as
        # the model nobody ran, and priced as it too.
        cost = cost_of(
            response.model,
            response.usage.input_tokens,
            response.usage.output_tokens,
            duration_ms,
        )
        answer = response.parsed_output
        if answer is None and response.stop_reason == "max_tokens":
            # The ceiling here is too low, which is a fault and not a fact
            # about the paper. An empty answer would mark the paper as stating
            # no gap, and every later run would pay for the same cut-off call.
            raise TruncatedAnswer(
                f"The answer passed {MOST_ANSWER_TOKENS} tokens and was cut off. "
                "Raise MOST_ANSWER_TOKENS."
            )
        # Nothing parsed for any other reason, such as a refusal, is the same
        # as a paper that states no gap. The call is still reported, because
        # it was still paid for.
        return (list(answer.sentences) if answer else []), cost

    def write_proposal(
        self, gap: Gap, solutions: list[Solution]
    ) -> tuple[ProposalDraft, ModelCost]:
        raise NotImplementedError(
            "The writer belongs to issue 11, which also gives it the chunks "
            "nearest the gap sentence."
        )

    def plain_summary(self, sentence: str) -> tuple[str, ModelCost]:
        raise NotImplementedError(
            "The plain summary belongs to issue 11, because it runs after the "
            "four free checks have dropped the weak quotes."
        )

    def judge(self, draft: ProposalDraft) -> tuple[decimal.Decimal, ModelCost]:
        raise NotImplementedError("The judge belongs to issue 12.")
