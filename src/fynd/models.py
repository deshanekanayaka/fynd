"""The paid calls, and what each one costs.

One class stands behind the Models seam, and all five of its calls are real:
the field screen, the gap sentences, the writer, the plain summary and the
judge.

Every answer arrives in a fixed shape, so nothing here reads English to find
out what a model said. A shape is all it guarantees, which is why the
sentences are checked against the paper by fynd.quotes afterwards.

A cost is reported and never written. This module has no database, so the
pipeline writes the model_calls row.
"""

import decimal
import os
import re
import time

import anthropic
import pydantic

from fynd.adapters import (
    FieldVerdict,
    Gap,
    JudgeVerdict,
    ModelCost,
    Paper,
    ProposalDraft,
    Solution,
)

# Settled on 3 December against measured runs. On one 5,445 word paper this
# model returned nine gap sentences for $0.017, where the strong model
# returned thirty eight for $0.249, and one gap sentence per paper is enough.
GAP_MODEL = "claude-haiku-4-5"

# The field screen of issue 66, which reads one title and one abstract and
# answers whether the paper is about the field. The cheap model, because that
# is the whole input and the call sits in front of the writer and the judge: a
# screen that cost what they cost would spend more than the reads it saves. It
# is the same model as the gap step, so PRICES already carries its price.
SCREEN_MODEL = "claude-haiku-4-5"

# The writer, chosen in the 3 December entry. This is the one answer a student
# reads and takes to a supervisor, which is why it is the strong model where
# the two steps around it are cheap. Measured there: one whole proposal costs
# $0.0766 across four paid calls.
WRITER_MODEL = "claude-opus-5"

# The plain summary, which restates one sentence it is given. The simplest work
# in the pipeline, so the cheap model does it. (3 December)
SUMMARY_MODEL = "claude-haiku-4-5"

# The judge, named in the 3 December table beside the writer. The strong model
# for the same reason: since the 3 December decision removed the review queue,
# this score is the only thing between a weak idea and a student reading it.
JUDGE_MODEL = "claude-opus-5"

# Dollars per million tokens, input then output, from Anthropic's pricing page
# on 14 December 2026.
PRICES = {
    GAP_MODEL: (decimal.Decimal("1.00"), decimal.Decimal("5.00")),
    WRITER_MODEL: (decimal.Decimal("5.00"), decimal.Decimal("25.00")),
}

# The snapshot date an answer's model name ends with, for example the
# -20251001 of claude-haiku-4-5-20251001. Eight digits exactly, so nothing
# else at the end of a name is mistaken for one.
DATED = re.compile(r"-\d{8}$")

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

# The name of the field screening prompt below, stored on every relevance
# answer it produces. Change the prompt, change this, and every stored answer
# given against the old wording stops being reused. (27 December)
FIELD_PROMPT_VERSION = "field-v1"

# What the ABSTRACT line says for a paper that has none, which is every paper
# stored before migration 009. A sentence and not an empty space, because an
# empty space reads as a prompt that failed to fill in, and the screen is told
# to say no when it cannot tell.
NO_ABSTRACT = (
    "none was stored for this paper, so answer from the title alone and say so "
    "in your reason."
)

# The question the field screen asks about one paper. The words are the ones
# issue 66 settled, because the exam of commit 2 scores this wording against
# thirty papers the owner labelled by hand, and a prompt that drifts from the
# one that was scored is a prompt nothing has measured.
#
# Saying no when unsure is deliberate. A wrong yes costs about eight pence,
# which is the read and the write, and a wrong no costs nothing while the
# search offers forty-nine papers and the run needs four.
FIELD_PROMPT = (
    "FIELD: {field}\n"
    "WHAT THAT MEANS: {meaning}\n\n"
    "TITLE: {title}\n"
    "ABSTRACT: {abstract}\n\n"
    "Answer yes only if the problem this paper works on sits inside that "
    "field.\n\n"
    "Say no when:\n"
    "- the word appears in another sense: the electricity a computer burns, "
    "the energy of a signal, an energy-based model\n"
    "- the field is named once as an example or a possible application, and "
    "the paper is really about something else\n"
    "- you cannot tell from the title and the summary\n\n"
    "Say yes even when the method is general, if the problem it is aimed at is "
    "in the field: a general image model tested on crop disease is "
    "agriculture, and a diabetes risk paper is healthcare whether or not it "
    "ever says the word."
)

# The question that turns one gap sentence into a proposal. It asks for four
# fields and no domain name, because the research domain is read off the
# paper's own arXiv category by fynd.domains and a model must not put a word
# on a filter button. (14 December)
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
    "not. If nothing comparable is listed, say what it builds that goes "
    "further than the gap sentence names, and claim nothing about work you "
    "were not shown. Never say what the paper as a whole did, stopped at or "
    "failed to do: you were shown one sentence out of it, so a sentence "
    "beginning \"the paper stops\" or \"the paper only states\" is a claim you "
    "cannot support.\n"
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

# The question that scores one written proposal out of ten. The five goals it
# names are G1 to G5 of docs/PRD.md, which are correct links, specific
# evidence, accurate plain summaries, defensible proposals and fast to a
# shortlist.
#
# Every band on the scale carries a written meaning. A score out of ten with no
# rubric is a mood, and nothing could then say whether an 8 this week means
# what an 8 meant last week, which is the calibration issue 16 measures.
#
# The bands break between 3 and 4, where the cut line of fynd.pipeline sits, so
# the model is never asked to put a proposal in a band that straddles the line.
#
# The length rule is there for verbosity bias, which is a judge scoring a
# longer answer higher for being longer. These four fields are meant to be
# short, so without the rule the rubric would quietly reward padding.
JUDGE_PROMPT = (
    "You grade final-year project proposals written for computer science "
    "students. Below is one proposal, the sentence it was built from, copied "
    "word for word out of a published paper, and the paper itself.\n\n"
    "Score the proposal out of ten against five goals. One, the paper is real "
    "and the quoted sentence is in it. Two, the sentence states a gap, a "
    "limitation or an unsolved problem, and not merely the field the paper "
    "sits in. Three, the proposal claims nothing the sentence does not "
    "support. Four, it says what it builds and how that differs from what "
    "exists. Five, a student could start on it from what is written here.\n\n"
    "The scale.\n"
    "8 to 10: the sentence states a real gap, every claim in the proposal "
    "follows from it, and the first step names something a student can go "
    "and get.\n"
    "6 to 7: the gap is real and the project is buildable, but one claim "
    "reaches past the sentence, or the first step is vague.\n"
    "4 to 5: the gap is real and the project is too broad to start on, or "
    "how it differs is not said.\n"
    "2 to 3: the sentence names the field the paper is in rather than a gap, "
    "or the project only restates what the paper already did.\n"
    "0 to 1: the sentence states no gap at all, or the proposal claims "
    "things the sentence does not support.\n\n"
    "Then give your reason in one or two sentences, naming what decided the "
    "score. A reason that only repeats the score teaches nobody anything.\n\n"
    "Judge the evidence and not the writing. A short proposal is not worse "
    "for being short, and a fluent one is not better for being fluent.\n\n"
    "PAPER: {paper_title} ({paper_year}), {paper_url}\n"
    "SECTION OF THE PAPER: {section}\n"
    "QUOTED SENTENCE: {sentence}\n\n"
    "PROPOSAL\n"
    "title: {title}\n"
    "problem: {problem}\n"
    "how it differs: {how_it_differs}\n"
    "getting started: {getting_started}"
)

# Room for several times the largest answer measured, which was thirty eight
# sentences. A ceiling, not a target.
MOST_ANSWER_TOKENS = 8000

# The writer answers four short fields, which is a few hundred tokens of words.
# The ceiling is far above that because this model thinks before it answers and
# the thinking is billed inside the ceiling. Generous on purpose: an unused
# ceiling costs nothing and a ceiling reached kills the run.
MOST_PROPOSAL_TOKENS = 16000

# One sentence out. A ceiling, not a target.
MOST_SUMMARY_TOKENS = 1000

# A yes or no and one sentence of reason, from the cheap model, which is the
# same size of answer as the plain summary above and gets the same ceiling. A
# ceiling, not a target.
MOST_FIELD_TOKENS = 1000

# The ends of the scale the rubric above is written on. The column carries the
# same rule as a check constraint, so a score outside them never reaches the
# database whichever writer sends it.
LOWEST_SCORE = 0
HIGHEST_SCORE = 10

# A number and two sentences out, from a model that thinks before it answers
# and is billed for that thinking inside the ceiling. The same ceiling as the
# writer, and for the same reason: an unused ceiling costs nothing and a
# ceiling reached kills the run.
MOST_JUDGE_TOKENS = 16000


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


class ModelUnreachable(Exception):
    """Nobody answered, so nothing was charged and nothing is known.

    Not a PaidCallFailed, because no call was served and there is no cost to
    report. The screen of issue 66 is the one step that carries on from this:
    the paper stays pending and the next run asks again, the same way a paper
    nobody could read waits for a free retry.

    It exists because the provider's own connection and timeout errors are
    httpx errors, and urllib.error.URLError does not catch them. The pipeline
    asked for the one it could name, and this is that name. (29 December)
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


class FieldAnswer(pydantic.BaseModel):
    """The shape every answer to FIELD_PROMPT has to arrive in.

    A boolean and not the word yes, because no code here reads English to find
    out what a model said. The reason is required by the shape and by the
    column, because an answer nobody can read is not evidence.
    """

    is_about: bool
    reason: str


class PlainSummary(pydantic.BaseModel):
    """The shape every answer to SUMMARY_PROMPT has to arrive in."""

    summary: str


class JudgedProposal(pydantic.BaseModel):
    """The shape every answer to JUDGE_PROMPT has to arrive in.

    The score is a whole number, because every band of the rubric is a whole
    number. The column stays numeric so the cut line can sit between two of
    them, which is what lets issue 16 move the line by half a point.

    No range here, and the reason is measured. The provider drops a numeric
    bound from the shape it is sent and writes it into the field's
    description instead, so a score of eighty would come back parsed and only
    then fail, as a validation error raised inside the call, before the cost
    of that call can be read. Then the money would be spent with no
    model_calls row to show it. The judge checks the range itself, on the
    answer it already holds, and the column is the guard that cannot be got
    round. (21 December)
    """

    score: int
    reason: str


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


def priced_as(model: str) -> str:
    """Work out which row of PRICES one answer's model name is priced by.

    An answer names the exact snapshot it came from, which carries the date
    it was published, as in claude-haiku-4-5-20251001. The prices are written
    against the name without it. Measured on 21 December, on the first real
    call this project ever made: the run died on a model with no price, after
    the call had already been paid for.

    Only a date is dropped, and nothing else. A name is matched whole first,
    so a future claude-opus-5-1 is a model nobody wrote a price for and is
    refused, rather than quietly charged at the price of claude-opus-5.

    Args:
        model: The model that served the call, as the answer named it.

    Returns:
        The key to price it by.
    """
    if model in PRICES:
        return model
    undated = DATED.sub("", model)
    return undated if undated in PRICES else model


def cost_of(model: str, tokens_in: int, tokens_out: int, duration_ms: int) -> ModelCost:
    """Work out what one call cost, in pounds.

    Args:
        model: The model that served the call, as the answer named it.
        tokens_in: Tokens the call sent.
        tokens_out: Tokens the call received.
        duration_ms: How long the call took.

    Returns:
        The facts of one model_calls row. The model is recorded exactly as
        the answer named it, snapshot date and all, even though the price
        comes from the name without it.

    Raises:
        KeyError: If that model has no price here. Failing is right, because a
            call with no price spends money the monthly cap cannot see.
    """
    input_price, output_price = PRICES[priced_as(model)]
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
    field_prompt_version = FIELD_PROMPT_VERSION

    def __init__(
        self,
        client: anthropic.Anthropic | None = None,
        api_key: str | None = None,
    ):
        """
        Args:
            client: What makes the calls. A test hands in its own, so the
                suite stays offline and spends nothing.
            api_key: The key to pay with. The command reads it out of the
                same .env file the connection string comes from, and it
                falls back to the environment, so a scheduled run needs no
                file on disk.
        """
        self.client = client or anthropic.Anthropic(
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY")
        )

    def is_about_field(
        self, paper: Paper, field: str, meaning: str
    ) -> tuple[FieldVerdict, ModelCost]:
        """Say whether one paper is about one field, and why.

        The title and the abstract are the whole input, which is the step
        systematic review teams call title and abstract screening. The full
        text is not read, because this call runs before the fetch and the point
        of it is to decide whether that fetch is worth paying for.

        Args:
            paper: The paper to screen. Its title and abstract are sent, and
                nothing else.
            field: The problem domain the run is searching in.
            meaning: The one sentence saying what that field means, which is
                the newest version stored for it.

        Returns:
            The answer and the reason, and what the call cost.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            EmptyAnswer: If nothing parsed, for example a refusal. The caller
                leaves the paper pending, because an unanswered screen is
                never a pass.
            ModelUnreachable: If the provider could not be reached at all, so
                nothing was charged and nothing is known about the paper.
            KeyError: If the answer came from a model with no price here.
        """
        prompt = FIELD_PROMPT.format(
            field=field,
            meaning=meaning,
            title=paper.title,
            abstract=paper.abstract or NO_ABSTRACT,
        )
        try:
            answer, cost = self._answer_in_shape(
                SCREEN_MODEL, prompt, FieldAnswer, MOST_FIELD_TOKENS
            )
        except anthropic.APIConnectionError as error:
            # The timeout is a subclass of this one, so both arrive here. The
            # name is translated at the seam, because the pipeline knows Fynd's
            # exceptions and not the provider's.
            raise ModelUnreachable(
                f"{SCREEN_MODEL} could not be reached: {error}"
            ) from error
        return FieldVerdict(is_about=answer.is_about, reason=answer.reason), cost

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
        answer, cost = self._answer_in_shape(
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
        answer, cost = self._answer_in_shape(
            SUMMARY_MODEL,
            SUMMARY_PROMPT.format(sentence=sentence),
            PlainSummary,
            MOST_SUMMARY_TOKENS,
        )
        return answer.summary, cost

    def _answer_in_shape(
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

    def judge(
        self, draft: ProposalDraft, gap: Gap, paper: Paper
    ) -> tuple[JudgeVerdict, ModelCost]:
        """Score a written proposal out of ten, and say why.

        The quote and the paper go in beside the draft. Four of the five goals
        this scores against are claims about evidence rather than about
        writing, so a judge shown the draft alone would be grading how the
        proposal reads. That is the partial-input baseline, and it is
        measurable: score the same proposals with the quote and the paper
        taken away, and if the scores barely move, the judge is reading the
        prose and not the evidence.

        One call. Asking again is the caller's decision, because only the
        pipeline can write the model_calls row for each try, and each try is
        paid for.

        Args:
            draft: The four written fields, from the writer.
            gap: The quoted sentence, and the section it sits under.
            paper: The paper the sentence was copied out of.

        Returns:
            The score and the reason, and what the call cost.

        Raises:
            TruncatedAnswer: If the answer hit the token ceiling.
            EmptyAnswer: If nothing parsed, for example a refusal, or if the
                score sits outside nought to ten. The caller asks again for
                both, because both are answers the judge could give properly
                on the next try.
            KeyError: If the answer came from a model with no price here.
        """
        prompt = JUDGE_PROMPT.format(
            paper_title=paper.title,
            paper_year=paper.year,
            paper_url=paper.url,
            section=gap.paper_section or "not recorded",
            sentence=gap.sentence,
            title=draft.title,
            problem=draft.problem,
            how_it_differs=draft.how_it_differs,
            getting_started=draft.getting_started,
        )
        answer, cost = self._answer_in_shape(
            JUDGE_MODEL, prompt, JudgedProposal, MOST_JUDGE_TOKENS
        )
        # Asked again rather than stored. A score of eighty from a slip would
        # sort to the top of the review queue, and the database refuses the
        # row anyway, which would kill the run at the step after this one.
        # Raised with its cost, so the paid try is recorded either way.
        if not LOWEST_SCORE <= answer.score <= HIGHEST_SCORE:
            raise EmptyAnswer(
                f"{JUDGE_MODEL} scored the proposal {answer.score}, which is "
                f"outside {LOWEST_SCORE} to {HIGHEST_SCORE}.",
                cost,
            )
        return (
            JudgeVerdict(score=decimal.Decimal(answer.score), reason=answer.reason),
            cost,
        )
