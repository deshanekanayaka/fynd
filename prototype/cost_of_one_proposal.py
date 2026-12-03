"""Throwaway: what does one proposal cost, and can a model find a gap at all?

This answers two questions before the real adapters get written.

1. What does one proposal cost in real money, so the budget stops being a guess.
2. Can a model read a real paper and quote a sentence where the authors say
   what is missing. Everything in Fynd rests on that one assumption, and
   nothing has tested it.

It is not the real adapters. There is no database, no caching layer, no
retries, and the search for software that already exists is left out, because
that step calls a web service and not a model, so it costs no money.

Run it with the key in TEMP_API in .env:

    python prototype/cost_of_one_proposal.py
"""

import decimal
import html
import os
import pathlib
import re
import sys
import time
import urllib.request

import anthropic
from pydantic import BaseModel

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fynd.cli import find_env_file, read_env_file  # noqa: E402
from quote_check import appears_in, flattened  # noqa: E402

# One real paper, open access under CC BY 4.0, found through the arXiv API with
# the query "crop disease" and "deep learning". A benchmark paper was chosen on
# purpose, because a benchmark states what the field still cannot do.
PAPER_ID = "2610.04456v1"
PAPER_TITLE = "Multi-Crop Leaf Disease Recognition: A Unified Benchmark and Cross-Region Study"
PAPER_URL = f"https://arxiv.org/abs/{PAPER_ID}"

# Dollars per million tokens, input then output.
PRICES = {
    "claude-opus-5": (decimal.Decimal("5.00"), decimal.Decimal("25.00")),
    "claude-haiku-4-5": (decimal.Decimal("1.00"), decimal.Decimal("5.00")),
}

# One model per step, settled on 3 December against measured runs. The cheap
# model copies sentences out of a paper and says one sentence again in plain
# words. The strong model writes what a student reads and scores what reaches
# the public catalog.
STEP_MODELS = {
    "find_gap_sentences": "claude-haiku-4-5",
    "write_proposal": "claude-opus-5",
    "plain_summary": "claude-haiku-4-5",
    "judge": "claude-opus-5",
}

CACHE = pathlib.Path(__file__).parent / f"paper-{PAPER_ID}.txt"


class Gap(BaseModel):
    sentence: str
    section: str
    why_it_is_a_gap: str


class Gaps(BaseModel):
    gaps: list[Gap]


class Draft(BaseModel):
    title: str
    problem: str
    how_it_differs: str
    getting_started: str
    research_domain: str


class Summary(BaseModel):
    plain_english: str


class Score(BaseModel):
    score: float
    reason: str


def paper_text() -> str:
    """Read the paper's body, from disk if it was fetched before."""
    if CACHE.exists():
        return CACHE.read_text()
    request = urllib.request.Request(
        f"https://arxiv.org/html/{PAPER_ID}",
        headers={"User-Agent": "Fynd-prototype/0.1 (research)"},
    )
    raw = urllib.request.urlopen(request, timeout=60).read().decode("utf-8", "replace")
    # Strip the tags rather than parse the page. A throwaway does not need a
    # parser, and the real adapter in issue 6 reads arXiv's own HTML properly.
    body = re.sub(r"(?is)<(script|style|nav|footer)\b.*?</\1>", " ", raw)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", body))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    CACHE.write_text(text)
    return text


class Meter:
    """Adds up what every call cost, so the run ends with one number."""

    def __init__(self):
        self.rows = []

    def call(self, step: str, output_format, prompt: str):
        """Make one call, record what it cost, and return what it produced."""
        model = STEP_MODELS[step]
        input_price, output_price = PRICES[model]
        started = time.monotonic()
        response = client.messages.parse(
            model=model,
            max_tokens=16000,
            messages=[{"role": "user", "content": prompt}],
            output_format=output_format,
        )
        took_ms = int((time.monotonic() - started) * 1000)
        usage = response.usage
        cost = (
            decimal.Decimal(usage.input_tokens) * input_price
            + decimal.Decimal(usage.output_tokens) * output_price
        ) / decimal.Decimal(1_000_000)
        self.rows.append((step, usage.input_tokens, usage.output_tokens, took_ms, cost))
        print(
            f"  {step:<20} {model:<17} in {usage.input_tokens:>6}  "
            f"out {usage.output_tokens:>5}  {took_ms/1000:>6.1f}s  ${cost:.4f}"
        )
        return response.parsed_output

    def report(self):
        total = sum(row[4] for row in self.rows)
        seconds = sum(row[3] for row in self.rows) / 1000
        print()
        print(f"One proposal: ${total:.4f} and {seconds:.0f} seconds across "
              f"{len(self.rows)} paid calls, one model per step.")
        print(f"Four proposals, the launch sample: about ${total * 4:.2f}.")
        print(f"A ten pound cap, at about $1.26 to the pound: roughly "
              f"{int(decimal.Decimal('12.60') / total)} proposals.")


values = read_env_file(find_env_file()) if find_env_file() else {}
api_key = os.environ.get("TEMP_API") or values.get("TEMP_API")
if not api_key:
    sys.exit("No TEMP_API in the environment or in .env.")

client = anthropic.Anthropic(api_key=api_key)
meter = Meter()

text = paper_text()
print(f"{PAPER_TITLE}\n{PAPER_URL}\n{len(text.split())} words of body text\n")

gaps = meter.call(
    "find_gap_sentences",
    Gaps,
    "Below is the full text of one research paper. Find every sentence where "
    "the authors say what is still missing, unsolved, or a limitation of their "
    "own work or of the field. Quote each sentence exactly as it appears, word "
    "for word, with no paraphrasing and no edits. Name the section it came "
    "from. If the paper states no such sentence, return an empty list rather "
    "than inventing one.\n\n"
    f"PAPER:\n{text}",
).gaps

flat_text = flattened(text)
kept = []
dropped = 0
for gap in gaps:
    if appears_in(gap.sentence, flat_text):
        kept.append(gap)
    else:
        dropped += 1
print(f"\n{len(gaps)} gap sentences found, {len(kept)} really in the paper, "
      f"{dropped} dropped by the quote check.")
for gap in kept[:3]:
    print(f"  ({gap.section}) {gap.sentence[:150]}")
gaps = kept

if not gaps:
    meter.report()
    sys.exit("No gaps, so there is nothing to write a proposal from.")

gap = gaps[0]
print()

draft = meter.call(
    "write_proposal",
    Draft,
    "You write final-year computer science project proposals for students. "
    "Below is a sentence from a research paper stating a gap, and the paper it "
    "came from. Write one project a single student can build in six months "
    "alongside other modules. Say what the problem is, how this project is "
    "different from what already exists, and how to start. Name the research "
    "domain in two or three words.\n\n"
    f"PAPER: {PAPER_TITLE}\nGAP SENTENCE: {gap.sentence}\n"
    f"WHY IT IS A GAP: {gap.why_it_is_a_gap}",
)

summary = meter.call(
    "plain_summary",
    Summary,
    "Say this sentence from a research paper again in day-to-day English, for "
    "a student who does not read papers. Say only what the sentence says. Add "
    "nothing.\n\n"
    f"SENTENCE: {gap.sentence}",
)

score = meter.call(
    "judge",
    Score,
    "Score this final-year project proposal out of ten for a computer science "
    "student. A ten is a project with a real gap behind it, buildable by one "
    "student in six months, and clearly different from what exists. A zero is "
    "vague, already solved, or too large. Give the score and one sentence of "
    "reason.\n\n"
    f"TITLE: {draft.title}\nPROBLEM: {draft.problem}\n"
    f"HOW IT DIFFERS: {draft.how_it_differs}\n"
    f"GETTING STARTED: {draft.getting_started}",
)

print(f"\nProposal: {draft.title}")
print(f"Research domain: {draft.research_domain}")
print(f"Judge: {score.score} out of 10. {score.reason}")
print(f"\nPlain English of the quote: {summary.plain_english}")
meter.report()
