"""Throwaway: does Haiku find a real gap on papers that do not advertise one?

One benchmark paper is an easy case, because a benchmark exists to say what the
field cannot do. This runs the same prompt over five more papers of different
kinds, three method papers, one semi-supervised method and one review, and asks
one question of each: did at least one gap sentence come back, and is every
sentence really in the paper.

    python prototype/haiku_on_five_papers.py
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

MODEL = "claude-haiku-4-5"
INPUT_PER_MILLION = decimal.Decimal("1.00")
OUTPUT_PER_MILLION = decimal.Decimal("5.00")

# Five papers of different kinds, so the easy case is not the only case.
PAPERS = [
    ("2611.06221v1", "method, federated learning"),
    ("2610.30225v1", "method, lightweight network"),
    ("2610.17996v1", "method, semi-supervised"),
    ("2601.21307v1", "method, parameter-efficient"),
    ("2510.24650v1", "review, precision agriculture"),
]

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


def paper_text(paper_id: str) -> str | None:
    """Read a paper's body, from disk if it was fetched before."""
    cache = pathlib.Path(__file__).parent / f"paper-{paper_id}.txt"
    if cache.exists():
        return cache.read_text()
    request = urllib.request.Request(
        f"https://arxiv.org/html/{paper_id}",
        headers={"User-Agent": "Fynd-prototype/0.1 (research)"},
    )
    try:
        raw = urllib.request.urlopen(request, timeout=60).read()
    except Exception as error:
        print(f"  could not fetch: {error}")
        return None
    raw = raw.decode("utf-8", "replace")
    body = re.sub(r"(?is)<(script|style|nav|footer)\b.*?</\1>", " ", raw)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", body))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    cache.write_text(text)
    return text


values = read_env_file(find_env_file()) if find_env_file() else {}
api_key = os.environ.get("TEMP_API") or values.get("TEMP_API")
if not api_key:
    sys.exit("No TEMP_API in the environment or in .env.")

client = anthropic.Anthropic(api_key=api_key)
total_cost = decimal.Decimal(0)
rows = []

for paper_id, kind in PAPERS:
    print(f"{paper_id}  ({kind})")
    text = paper_text(paper_id)
    if text is None:
        rows.append((paper_id, kind, None, None, None))
        continue
    started = time.monotonic()
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": PROMPT + text}],
        output_format=Gaps,
    )
    seconds = time.monotonic() - started
    gaps = response.parsed_output.gaps
    flat_text = flattened(text)
    verbatim = 0
    invented = []
    for gap in gaps:
        if appears_in(gap.sentence, flat_text):
            verbatim += 1
        else:
            invented.append(gap.sentence)
    usage = response.usage
    cost = (
        decimal.Decimal(usage.input_tokens) * INPUT_PER_MILLION
        + decimal.Decimal(usage.output_tokens) * OUTPUT_PER_MILLION
    ) / decimal.Decimal(1_000_000)
    total_cost += cost
    rows.append((paper_id, kind, len(gaps), verbatim, cost))
    print(f"  {len(text.split()):>5} words, {len(gaps)} quotes, {verbatim} verbatim, "
          f"{seconds:.1f}s, ${cost:.4f}")
    for sentence in invented:
        print(f"  NOT IN THE PAPER: {sentence[:160]}")
    if gaps:
        print(f"  first: ({gaps[0].section}) {gaps[0].sentence[:140]}")
    print()

print("-" * 66)
usable = 0
clean = 0
for paper_id, kind, found, verbatim, cost in rows:
    if found is None:
        print(f"{paper_id:<14} could not be read")
        continue
    if verbatim >= 1:
        usable += 1
    if found == verbatim:
        clean += 1
    print(f"{paper_id:<14} {found} quotes, {verbatim} verbatim, ${cost:.4f}")
read = len([row for row in rows if row[2] is not None])
print(f"\n{usable} of {read} papers gave at least one real gap sentence.")
print(f"{clean} of {read} papers came back with no invented quote.")
print(f"Total spend for this run: ${total_cost:.4f}")
