"""The paid calls, and what each one costs.

One class stands behind the Models seam. The gap sentences, the writer and the
plain summary are real. The judge belongs to issue 12.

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

# The writer, chosen in the 3 December entry. This is the one answer a student
# reads and takes to a supervisor, which is why it is the strong model where
# the two steps around it are cheap. Measured there: one whole proposal costs
# $0.0766 across four paid calls.
WRITER_MODEL = "claude-opus-5"

# The plain summary, which restates one sentence it is given. The simplest work
# in the pipeline, so the cheap model does it. (3 December)
SUMMARY_MODEL = "claude-haiku-4-5"

# Dollars per million tokens, input then output, from Anthropic's pricing page
# on 14 December 2026.
PRICES = {
    GAP_MODEL: (decimal.Decimal("1.00"), decimal.Decimal("5.00")),
    WRITER_MODEL: (decimal.Decimal("5.00"), decimal.Decimal("25.00")),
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

# The question that turns one gap sentence into a proposal. It asks for four
# fields and no domain name: the research domain is read off the paper's own
# arXiv category by fynd.domains, so a model cannot put a name on a filter
# button. (14 December)
#
# The existing solutions arrive as text the caller built, because the list is
# empty until issue 10 is built and an empty list has to read as a sentence
# rather than as a missing paragraph.
WRITER_PROMPT = (
    "You write final-year project proposals for computer science students, "
    "from gaps that researchers stated themselves.\n\n"
    "Below is one sentence, copied word for word out of a published paper, "
    "where its authors say what is still missing. Write a project a student "
    "can build in about six months, which attacks that gap.\n\n"
    "Answer four things.\n"
    "title: what the project is, in under ten words, with no colon in it.\n"
    "problem: the real-world problem, in one or two sentences, in day-to-day "
    "words a reader outside the field understands.\n"
    "how_it_differs: what this project does that the existing work below does "
    "not. If nothing comparable is listed, say what it does that the paper "
    "itself stops short of, and claim nothing about work you were not shown.\n"
    "getting_started: the first concrete step, naming the kind of data or tool "
    "to start with.\n\n"
    "Three rules. Write plainly, because the reader is a student who has not "
    "read this paper. Claim nothing the sentence does not support. Never name "
    "a dataset, a tool or a paper you are not certain exists, because a "
    "student will go looking for it.\n\n"
    "SECTION OF THE PAPER: {section}\n\n"
    "GAP SENTENCE: {sentence}\n\n"
    "WHAT ALREADY EXISTS:\n{solutions}"
)

# What the writer is told when issue 10 has found nothing, which is every run
# until issue 10 is built. A sentence and not an empty space, because an empty
# space reads as a prompt that failed to fill in.
NO_SOLUTIONS = "Nothing comparable was found."

# The question that says one quoted sentence again in day-to-day words. G3 of
# docs/PRD.md is the rule it enforces: the summary may say less than the quote
# and never more, because a summary that adds one true but unstated fact is
# still a failure here.
SUMMARY_PROMPT = (
    "Below is one sentence from a research paper. Say the same thing again in "
    "one sentence of day-to-day words, for a reader who has not read the "
    "paper.\n\n"
    "Say only what this sentence says. Add no fact of your own, however true, "
    "and name nothing the sentence does not name. Saying less is allowed and "
    "saying more is not.\n\n"
    "SENTENCE: {sentence}"
)

# Room for several times the largest answer measured, which was thirty eight
# sentences. A ceiling, not a target.
MOST_ANSWER_TOKENS = 8000

# The writer answers four short fields, so the words it returns are a few
# hundred tokens. The ceiling is far above that because the writer model thinks
# before it answers, that thinking is billed inside this ceiling, and a hard
# think on one gap sentence can run long. An unused ceiling costs nothing and a
# ceiling reached kills the run, so it is generous on purpose.
MOST_PROPOSAL_TOKENS = 16000

# One sentence out. A ceiling, not a target.
MOST_SUMMARY_TOKENS = 1000


class PaidCallFailed(Exception):
    """A paid call that failed after the provider had already charged for it.

    The cost rides on the exception, because the money was spent whatever the
    answer was. The pipeline catches this, writes the model_calls row and
    raises again, which is what keeps the monthly cap of issue 4 honest. The
    gap step needs none of this: an answer that never arrived means a paper
    with no gap there, so it reports its cost and returns.
    """

    def __init__(self, message: str, cost: ModelCost):
        """
        Args:
            message: What went wrong, for a person reading the run record.
            cost: What the call cost before it failed.
        """
        super().__init__(message)
        self.cost = cost


class TruncatedAnswer(PaidCallFailed):
    """An answer that ran past its ceiling, so some of it never arrived."""


class EmptyAnswer(PaidCallFailed):
    """A paid call that returned no answer at all.

    The gap step treats nothing parsed as a paper that states no gap, because
    a paper really can state none. The writer and the summary have no such
    reading: the quote in front of them already passed all four checks, so an
    empty answer is a fault, and a proposal with an empty title must never
    reach the database.
    """


class GapSentences(pydantic.BaseModel):
    """The shape every answer to GAP_PROMPT has to arrive in."""

    sentences: list[str]


class WrittenProposal(pydantic.BaseModel):
    """The shape every answer to WRITER_PROMPT has to arrive in.

    Four fields and no research domain, which is the 14 December decision in
    the type: the writer cannot name a domain because it is never asked for
    one.
    """

    title: str
    problem: str
    how_it_differs: str
    getting_started: str


class PlainSummary(pydantic.BaseModel):
    """The shape every answer to SUMMARY_PROMPT has to arrive in."""

    summary: str


def solutions_as_text(solutions: list[Solution]) -> str:
    """Write the existing solutions out for the writer prompt.

    Args:
        solutions: What issue 10 found, which is empty until it is built.

    Returns:
        One line per solution, or NO_SOLUTIONS when there are none.
    """
    if not solutions:
        return NO_SOLUTIONS
    return "\n".join(
        f"- {solution.name} ({solution.kind}): {solution.url}"
        for solution in solutions
    )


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
                "Raise MOST_ANSWER_TOKENS.",
                cost,
            )
        # Nothing parsed for any other reason, such as a refusal, is the same
        # as a paper that states no gap. The call is still reported, because
        # it was still paid for.
        return (list(answer.sentences) if answer else []), cost

    def write_proposal(
        self, gap: Gap, solutions: list[Solution]
    ) -> tuple[ProposalDraft, ModelCost]:
        """Write a proposal for one gap, knowing what already exists.

        The draft carries no research domain. The pipeline reads that off the
        paper's own arXiv category, so this call is never asked to name one.
        (14 December)

        The paragraphs nearest the gap sentence are not sent yet. That is
        issue 29, which also decides that the search stays inside the one
        paper the sentence came from.

        Args:
            gap: The sentence, and the section of the paper it sits under.
            solutions: What already exists, which is empty until issue 10.

        Returns:
            The four written fields, and what the call cost.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            EmptyAnswer: If nothing parsed, for example a refusal.
            KeyError: If the answer came from a model with no price here.
        """
        prompt = WRITER_PROMPT.format(
            section=gap.paper_section or "not recorded",
            sentence=gap.sentence,
            solutions=solutions_as_text(solutions),
        )
        answer, cost = self._parse(
            WRITER_MODEL, prompt, WrittenProposal, MOST_PROPOSAL_TOKENS
        )
        return (
            ProposalDraft(
                title=answer.title,
                problem=answer.problem,
                how_it_differs=answer.how_it_differs,
                getting_started=answer.getting_started,
            ),
            cost,
        )

    def plain_summary(self, sentence: str) -> tuple[str, ModelCost]:
        """Say one quoted sentence again in day-to-day words.

        Nothing here measures whether the summary stayed inside the sentence.
        The prompt asks for it and a shape is all a shape guarantees, which is
        the same standing rule the gap sentences follow. Measuring it is the
        faithfulness work the ticket names.

        Args:
            sentence: The quote, word for word as the paper holds it.

        Returns:
            The one-sentence summary, and what the call cost.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            EmptyAnswer: If nothing parsed, for example a refusal.
            KeyError: If the answer came from a model with no price here.
        """
        answer, cost = self._parse(
            SUMMARY_MODEL,
            SUMMARY_PROMPT.format(sentence=sentence),
            PlainSummary,
            MOST_SUMMARY_TOKENS,
        )
        return answer.summary, cost

    def _parse(
        self,
        model: str,
        prompt: str,
        shape: type[pydantic.BaseModel],
        most_tokens: int,
    ) -> tuple[pydantic.BaseModel, ModelCost]:
        """Make one call that must come back in a fixed shape.

        The two paid steps of issue 11 differ only in their model, their prompt
        and their shape, so the call, the clock and the cost live here once.
        The gap step keeps its own copy, because an empty answer means
        something different there: a paper that states no gap.

        No temperature is set. The writer model rejects the sampling settings
        outright, and the shape is what holds the answer steady instead.

        Args:
            model: The model to ask.
            prompt: The whole question.
            shape: The pydantic class the answer must arrive in.
            most_tokens: The ceiling for the answer.

        Returns:
            The parsed answer, and what the call cost.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            EmptyAnswer: If nothing parsed for any other reason.
            KeyError: If the answer came from a model with no price here.
        """
        started = time.monotonic()
        response = self.client.messages.parse(
            model=model,
            max_tokens=most_tokens,
            messages=[{"role": "user", "content": prompt}],
            output_format=shape,
        )
        duration_ms = int((time.monotonic() - started) * 1000)
        # The model the answer names, and not the one that was asked for, for
        # the reason the gap step gives above.
        cost = cost_of(
            response.model,
            response.usage.input_tokens,
            response.usage.output_tokens,
            duration_ms,
        )
        answer = response.parsed_output
        if answer is None and response.stop_reason == "max_tokens":
            raise TruncatedAnswer(
                f"The answer passed {most_tokens} tokens and was cut off. "
                f"Raise the ceiling for {model}.",
                cost,
            )
        if answer is None:
            raise EmptyAnswer(
                f"{model} returned no answer, and stopped because "
                f"{response.stop_reason}.",
                cost,
            )
        return answer, cost

    def judge(self, draft: ProposalDraft) -> tuple[decimal.Decimal, ModelCost]:
        raise NotImplementedError("The judge belongs to issue 12.")
