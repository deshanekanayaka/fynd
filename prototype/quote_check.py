"""The check that decides whether a quoted sentence is really in the paper.

This is the one free gate in the pipeline, and the measured runs showed it
decides everything: with a character for character search, a cheap model looks
like it invents sentences, and with this one it invents none.

Three things differ between a sentence as a model quotes it and the same
sentence as the extracted text holds it. None of them changes a word.

1. Typography. The paper carries curly quotation marks and long dashes where
   the model writes plain ones.
2. Spacing. Stripping HTML tags leaves stray spaces, as in "Finally , issues".
3. Reference markers. The paper writes "field conditions [29]." and a model
   quoting it writes "field conditions.".

Everything else is left alone, so a reworded sentence still fails.
"""

import re

TYPOGRAPHY = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-",
    "—": "-", "―": "-", "−": "-",
    " ": " ", " ": " ", " ": " ", " ": " ",
    "…": "...",
}

CITATION = re.compile(r"\s*\[\s*\d+(?:\s*[,-]\s*\d+)*\s*\]")


def flattened(value: str) -> str:
    """Make two spellings of the same sentence look the same.

    Args:
        value: A sentence, or a whole paper.

    Returns:
        The same text with typography, spacing and reference markers
        normalized. No word is changed, added or removed.
    """
    for fancy, plain in TYPOGRAPHY.items():
        value = value.replace(fancy, plain)
    value = re.sub(r"\s+", " ", value)
    value = CITATION.sub("", value)
    value = re.sub(r" ([,.;:!?%)\]])", r"\1", value)
    value = re.sub(r"([(\[]) ", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def appears_in(sentence: str, flat_paper: str) -> bool:
    """Say whether the paper really holds this sentence.

    Args:
        sentence: The sentence a model says it quoted.
        flat_paper: The paper, already passed through flattened().

    Returns:
        True if the words match exactly once the two are normalized.
    """
    return flattened(sentence.strip('" ')) in flat_paper
