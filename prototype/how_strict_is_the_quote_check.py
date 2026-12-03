"""Throwaway: how many failed quotes were only spaced differently?

The quote check decides what reaches a page. This runs the worst paper from the
five, the review, and scores the same quotes two ways: a character for
character search, and a search after runs of whitespace are collapsed on both
sides. The difference is the number of real sentences a strict check throws
away for no reason.

    python prototype/how_strict_is_the_quote_check.py
"""

import decimal
import json
import os
import pathlib
import re
import sys

import anthropic
from pydantic import BaseModel

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))
from fynd.cli import find_env_file, read_env_file  # noqa: E402

MODEL = "claude-haiku-4-5"
PAPER_ID = "2510.24650v1"  # the review, 42 quotes and 8 of them not found
CACHE = pathlib.Path(__file__).parent / f"paper-{PAPER_ID}.txt"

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


# What a publisher's typography does to a sentence, and what stripping HTML
# tags does to it. None of these change a word, so none of them should decide
# whether a quote counts as found.
TYPOGRAPHY = {
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"',
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-",
    "\u2014": "-", "\u2015": "-", "\u2212": "-",
    "\u00a0": " ", "\u2009": " ", "\u200a": " ", "\u202f": " ",
    "\u2026": "...",
}


def flattened(value: str) -> str:
    """Make two spellings of the same sentence look the same.

    Collapses runs of whitespace, turns a publisher's curly marks into plain
    ones, and removes the space that tag stripping leaves before punctuation.
    It changes no word.
    """
    for fancy, plain in TYPOGRAPHY.items():
        value = value.replace(fancy, plain)
    value = re.sub(r"\s+", " ", value)
    # A reference marker is not part of the sentence. The paper writes "field
    # conditions [29]." and a model quoting it writes "field conditions.", so a
    # check that keeps the marker calls a real quote invented.
    value = re.sub(r"\s*\[\s*\d+(?:\s*[,-]\s*\d+)*\s*\]", "", value)
    value = re.sub(r" ([,.;:!?%)\]])", r"\1", value)
    value = re.sub(r"([(\[]) ", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


values = read_env_file(find_env_file()) if find_env_file() else {}
api_key = os.environ.get("TEMP_API") or values.get("TEMP_API")
if not api_key:
    sys.exit("No TEMP_API in the environment or in .env.")

client = anthropic.Anthropic(api_key=api_key)
text = CACHE.read_text()
flat_text = flattened(text)

response = client.messages.parse(
    model=MODEL,
    max_tokens=16000,
    messages=[{"role": "user", "content": PROMPT + text}],
    output_format=Gaps,
)
gaps = response.parsed_output.gaps
usage = response.usage
cost = (
    decimal.Decimal(usage.input_tokens) * decimal.Decimal("1.00")
    + decimal.Decimal(usage.output_tokens) * decimal.Decimal("5.00")
) / decimal.Decimal(1_000_000)

strict = 0
flat = 0
rescued = []
missing = []
for gap in gaps:
    sentence = gap.sentence.strip('" ')
    if sentence in text:
        strict += 1
    if flattened(sentence) in flat_text:
        flat += 1
        if sentence not in text:
            rescued.append(sentence)
    else:
        missing.append(sentence)

# Saved so a later change to the check can be scored without paying again.
pathlib.Path(__file__).parent.joinpath(f"quotes-{PAPER_ID}.json").write_text(
    json.dumps([gap.model_dump() for gap in gaps], indent=1)
)

print(f"{PAPER_ID}, {len(gaps)} quotes, ${cost:.4f}\n")
print(f"character for character: {strict} pass, {len(gaps) - strict} fail")
print(f"typography normalized:   {flat} pass, {len(gaps) - flat} fail")
print(f"\n{len(rescued)} quote(s) rescued by normalizing typography alone:")
for sentence in rescued:
    print(f"  {sentence[:150]}")
print(f"\n{len(missing)} quote(s) still not in the paper, so the words differ:")
for sentence in missing:
    print(f"  {sentence[:150]}")
