"""Throwaway: does a cheaper model find the same gap sentences?

Gap finding is three quarters of what one proposal costs, and it is copying
sentences out of a paper rather than judging anything, so a cheaper model may
do it just as well. This runs the same paper and the same prompt through three
models and prints what each one found, what it cost, and how long it took.

The number that matters is not how many sentences come back. It is how many of
them appear in the paper word for word, because a quote that is not in the
paper is the one defect Fynd cannot ship.

    python prototype/compare_models_on_gaps.py
"""

import decimal
import os
import pathlib
import sys
import time

import anthropic
from pydantic import BaseModel

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))
from fynd.cli import find_env_file, read_env_file  # noqa: E402

PAPER_ID = "2610.04456v1"
CACHE = pathlib.Path(__file__).parent / f"paper-{PAPER_ID}.txt"

# Dollars per million tokens, input then output.
PRICES = {
    "claude-opus-5": (decimal.Decimal("5.00"), decimal.Decimal("25.00")),
    "claude-sonnet-5": (decimal.Decimal("2.00"), decimal.Decimal("10.00")),
    "claude-haiku-4-5": (decimal.Decimal("1.00"), decimal.Decimal("5.00")),
}

PROMPT = (
    "Below is the full text of one research paper. Find every sentence where "
    "the authors say what is still missing, unsolved, or a limitation of their "
    "own work or of the field. Quote each sentence exactly as it appears, word "
    "for word, with no paraphrasing and no edits. Name the section it came "
    "from. If the paper states no such sentence, return an empty list rather "
    "than inventing one.\n\nPAPER:\n"
)


class Gap(BaseModel):
    sentence: str
    section: str
    why_it_is_a_gap: str


class Gaps(BaseModel):
    gaps: list[Gap]


values = read_env_file(find_env_file()) if find_env_file() else {}
api_key = os.environ.get("TEMP_API") or values.get("TEMP_API")
if not api_key:
    sys.exit("No TEMP_API in the environment or in .env.")
if not CACHE.exists():
    sys.exit("Run cost_of_one_proposal.py first, so the paper is on disk.")

client = anthropic.Anthropic(api_key=api_key)
text = CACHE.read_text()

print(f"{len(text.split())} words of body text, same paper for every model.\n")
print(f"{'model':<18} {'quotes':>6} {'verbatim':>9} {'in':>7} {'out':>6} "
      f"{'secs':>6} {'cost':>8}")
print("-" * 66)

results = []
for model, (input_price, output_price) in PRICES.items():
    started = time.monotonic()
    response = client.messages.parse(
        model=model,
        max_tokens=16000,
        messages=[{"role": "user", "content": PROMPT + text}],
        output_format=Gaps,
    )
    seconds = time.monotonic() - started
    gaps = response.parsed_output.gaps
    # The check that matters: is the quote really in the paper, character for
    # character. Surrounding quote marks and spaces are stripped first, because
    # a model sometimes wraps the sentence it copied.
    verbatim = 0
    for gap in gaps:
        if gap.sentence.strip('" ') in text:
            verbatim += 1
    usage = response.usage
    cost = (
        decimal.Decimal(usage.input_tokens) * input_price
        + decimal.Decimal(usage.output_tokens) * output_price
    ) / decimal.Decimal(1_000_000)
    results.append((model, gaps, verbatim, cost))
    print(f"{model:<18} {len(gaps):>6} {verbatim:>9} {usage.input_tokens:>7} "
          f"{usage.output_tokens:>6} {seconds:>6.1f} ${cost:>7.4f}")

print()
for model, gaps, verbatim, cost in results:
    invented = len(gaps) - verbatim
    verdict = "clean" if invented == 0 else f"{invented} quote(s) NOT in the paper"
    print(f"{model}: {verdict}")
    if invented:
        for gap in gaps:
            if gap.sentence.strip('" ') not in text:
                print(f"    invented: {gap.sentence[:160]}")

cheapest = min(results, key=lambda row: row[3])
dearest = max(results, key=lambda row: row[3])
print(f"\n{cheapest[0]} costs {dearest[3] / cheapest[3]:.0f} times less than "
      f"{dearest[0]} for this step.")
