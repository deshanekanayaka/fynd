"""The check that decides whether a quoted sentence is really in the paper.

This is the one free gate in the pipeline, and the measurement of 3 December
showed it decides more than the model does. Against a character for character
search a cheap model looked like it had invented eleven sentences across four
papers, and every one of those sentences was in the paper.

Three things differ between a sentence as a model quotes it and the same
sentence as the extracted text holds it. None of them changes a word.

1. Punctuation. The paper carries curly quotation marks and long dashes where
   the model writes plain ones.
2. Spacing. Stripping tags leaves stray spaces, as in "Finally , issues".
3. Reference markers. The paper writes "field conditions [29]." and a model
   quoting it writes "field conditions.".

Everything else is left alone, so a reworded sentence still fails. That is the
point of the gate: a reader who opens the paper has to find the sentence.

One rule here is about titles rather than sentences. plain_words cuts a title
down to its bare words, and both the fetch of issue 6 and check 3 of issue 8
compare titles with it. It sits beside the sentence rule because both answer
the same question, which is whether two pieces of text say the same thing.
"""

import re
import unicodedata
from collections.abc import Iterable

# Where each section starts in the joined paper, with its heading.
SectionStarts = tuple[tuple[int, str | None], ...]

# The character as the paper carries it on the left, and the one a model types
# on the right. Written out rather than taken from a library, because a library
# that decides two characters are equal may one day decide that of two words.
PAPER_PUNCTUATION_MADE_PLAIN = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-",
    "—": "-", "―": "-", "−": "-",
    " ": " ", " ": " ", " ": " ", " ": " ",
    "…": "...",
}

# "[29]", "[3, 4]" or "[7-9]", with any space in front of it. The author wrote
# the sentence, and the marker was added to point at the reference list.
REFERENCE_MARKERS_TO_REMOVE = re.compile(r"\s*\[\s*\d+(?:\s*[,-]\s*\d+)*\s*\]")


def plain_words(title: str) -> list[str]:
    """Cut one title down to its words, so two spellings of it still match.

    Two services record one paper's title with different punctuation and
    different capitals. The fetch of issue 6 compares titles to refuse a wrong
    work from OpenAlex, and check 3 of issue 8 compares the recorded title
    against the words of the paper that was read. One function for both, so
    the two can never disagree about what matching means.

    Args:
        title: A paper title.

    Returns:
        The lower case words, with every mark of punctuation dropped. An empty
        list for a title written in a script this leaves nothing of.
    """
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).split()


def bare_letters(text: str) -> str:
    """Cut text down to its letters and digits, so one title matches another.

    This is the title rule, and it is deliberately blunter than the sentence
    rule above. A parsed PDF breaks a title across a line with a hyphen, and
    it carries a ligature where the author typed two letters, so a word by
    word comparison of a real title against a real parsed paper fails on
    papers that are the right ones. Dropping every space and mark leaves the
    letters, and a hyphen at a line end, a ligature, an accent and a comma all
    stop mattering.

    What it costs is that a title that is the opening of a longer title now
    matches it. That is the cheap direction to be wrong in: a paper wrongly
    kept still has to pass the quote check and the judge, and a paper wrongly
    dropped on its title is settled for good.

    Args:
        text: A title, or a whole paper.

    Returns:
        The lower case letters and digits, with everything else removed. An
        accent is dropped and a ligature becomes its letters, because the two
        services that record one title do not always agree on either.
    """
    plain = unicodedata.normalize("NFKD", text).lower()
    return re.sub(r"[^a-z0-9]+", "", plain)


def to_one_spelling(text: str) -> str:
    """Put one piece of text into the spelling both sides are compared in.

    Args:
        text: A sentence, or a whole paper.

    Returns:
        The same text with its punctuation, its spacing and its reference
        markers all spelled the one way. No word is changed, added or removed.
    """
    for in_the_paper, plain in PAPER_PUNCTUATION_MADE_PLAIN.items():
        text = text.replace(in_the_paper, plain)
    text = re.sub(r"\s+", " ", text)
    text = REFERENCE_MARKERS_TO_REMOVE.sub("", text)
    # The space a dropped tag left before punctuation, or after an opening
    # bracket. Spacing, and not a word.
    text = re.sub(r" ([,.;:!?%)\]])", r"\1", text)
    text = re.sub(r"([(\[]) ", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def join_sections(sections: Iterable[tuple[str | None, str]]) -> tuple[str, SectionStarts]:
    """Join a paper's sections into the one string the check searches.

    A stored position is an offset into the string this returns, and this
    function rebuilds that string from the cached copy, so a position still
    means the same thing months later.

    Args:
        sections: The heading and the words of each section, in the order the
            paper has them. A heading is None where the source carries none.
            Plain pairs rather than a Fynd type, so this module needs neither
            the database nor the adapters.

    Returns:
        The whole paper as one string, in the one spelling, and where each
        section starts in it. A section with nothing in it takes no place in
        either.
    """
    joined: list[str] = []
    starts: list[tuple[int, str | None]] = []
    next_start = 0
    for heading, words in sections:
        # The heading is kept, because the author wrote it and because this
        # string then holds the same words as FullTextResult.text.
        piece = to_one_spelling(f"{heading}\n{words}" if heading else words)
        if not piece:
            continue
        starts.append((next_start, heading))
        joined.append(piece)
        # The one space that joins this piece to the next one.
        next_start += len(piece) + 1
    return " ".join(joined), tuple(starts)


def section_at(position: int, starts: SectionStarts) -> str | None:
    """Name the section a position falls inside.

    Args:
        position: An offset into the string join_sections() returned.
        starts: Where each section starts, from the same call.

    Returns:
        The heading of the section holding that position, or None when the
        paper carries no headings.
    """
    heading = None
    for start, name in starts:
        if start > position:
            break
        heading = name
    return heading


def position_in(sentence: str, paper: str) -> int | None:
    """Say where the paper holds this sentence, or that it does not.

    The position and the yes-or-no answer come from one search, because two
    searches of the same string could disagree and then a stored offset would
    point at words nobody checked.

    A sentence the paper holds twice, which is what an author who restates a
    limitation in the abstract and again in the conclusion leaves, is answered
    with the first of the two. Both are real places in the paper.

    Args:
        sentence: The sentence a model says it quoted.
        paper: The whole paper, as join_sections() returned it.

    Returns:
        Where the sentence starts, or None when the paper does not hold it
        word for word.
    """
    # Flattened before the marks come off, because a model quotes inside the
    # paper's curly marks as often as inside plain ones.
    looking_for = to_one_spelling(sentence).strip('" ')
    # str.find answers 0 for the empty string, so without this a degenerate
    # answer stores a quote with no words in it under the first heading.
    if not looking_for:
        return None
    position = paper.find(looking_for)
    return None if position < 0 else position
