"""BM25, worked on the five real papers in prototype/.

BM25 is the keyword search everything else is compared against, and #32 measures
Fynd's paper search against it. The formula looks arbitrary until you watch its
three parts answer three separate questions, so this file prints each part on
real text instead of explaining it.

Run it with:

    .venv/bin/python learn/bm25.py

Nothing here is part of Fynd. It reads the five agriculture papers already in
prototype/ and writes nothing.
"""

import collections
import math
import pathlib
import re

PAPERS = pathlib.Path(__file__).parent.parent / "prototype"

# How many words go in one chunk. 300 words is about 400 tokens, which is the
# size the reading used, and it leaves roughly 1,000 chunks across five papers.
# That is enough chunks for a word's rarity to mean something.
WORDS_PER_CHUNK = 300

# The two knobs of BM25, at the values nearly everybody uses. k1 decides how
# fast a repeated word stops helping, and b decides how hard a long chunk is
# punished for being long.
K1 = 1.2
B = 0.75


def words_of(text: str) -> list[str]:
    """Cut text into lower case words, the way an index does.

    Args:
        text: Any text.

    Returns:
        The words, with punctuation dropped. A real index also drops the
        commonest words and cuts endings off, and this one does neither,
        because the point here is to watch the arithmetic.
    """
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).split()


def chunks_of_every_paper() -> list[tuple[str, list[str]]]:
    """Cut all five papers into chunks of WORDS_PER_CHUNK words.

    Returns:
        One pair per chunk, holding the paper it came from and its words.
    """
    chunks = []
    for path in sorted(PAPERS.glob("*.txt")):
        words = words_of(path.read_text())
        for start in range(0, len(words), WORDS_PER_CHUNK):
            chunks.append((path.stem, words[start : start + WORDS_PER_CHUNK]))
    return chunks


def chunks_holding(word: str, chunks: list[tuple[str, list[str]]]) -> int:
    """Count how many chunks hold a word at least once."""
    found = 0
    for _, words in chunks:
        if word in words:
            found += 1
    return found


def idf(word: str, chunks: list[tuple[str, list[str]]]) -> float:
    """Say how informative a word is, which is BM25's first part.

    The ratio inside the logarithm is the chunks without the word over the
    chunks with it, so a rare word scores high and a word in every chunk scores
    near zero. The logarithm is there only to stop a very rare word from
    swamping everything: a ratio of ten, a hundred and a thousand becomes one,
    two and three.

    The 1 + is the form Lucene and Postgres use. Without it, a word in more
    than half the chunks scores below zero, and a negative score would mean
    that holding a common word made a chunk worse than not holding it.

    Args:
        word: The word to weigh.
        chunks: Every chunk.

    Returns:
        The weight of that word, which is zero for a word in every chunk.
    """
    total = len(chunks)
    holding = chunks_holding(word, chunks)
    return math.log(1 + (total - holding + 0.5) / (holding + 0.5))


def saturating(count: int, length: int, average_length: float) -> float:
    """Say how much a repeated word helps, which is BM25's other two parts.

    Two questions in one expression. How often does the chunk say the word, and
    is the chunk simply long? The first mention is worth the most, the second
    is worth less, and the curve flattens at K1 + 1 however often the word
    appears. The length part divides by how long the chunk is against the
    average, so a chunk twice the average has to say a word more often to score
    the same.

    Args:
        count: How often the word appears in this chunk.
        length: How many words the chunk holds.
        average_length: The average chunk length.

    Returns:
        The part of the score that is about this chunk rather than this word.
    """
    length_part = 1 - B + B * length / average_length
    return count * (K1 + 1) / (count + K1 * length_part)


def score(query: str, chunks: list[tuple[str, list[str]]]) -> list[tuple[float, int]]:
    """Score every chunk against a query, best first.

    Args:
        query: What a reader typed.
        chunks: Every chunk.

    Returns:
        One pair per chunk holding its score and its position in the list.
    """
    average_length = sum(len(words) for _, words in chunks) / len(chunks)
    weights = {word: idf(word, chunks) for word in words_of(query)}
    scored = []
    for position, (_, words) in enumerate(chunks):
        counted = collections.Counter(words)
        total = 0.0
        for word, weight in weights.items():
            if counted[word]:
                total += weight * saturating(
                    counted[word], len(words), average_length
                )
        scored.append((total, position))
    scored.sort(reverse=True)
    return scored


def main() -> None:
    """Print the three parts of BM25, then two searches."""
    chunks = chunks_of_every_paper()
    lengths = [len(words) for _, words in chunks]
    average_length = sum(lengths) / len(chunks)
    print(f"{len(chunks)} chunks from five papers, {average_length:.0f} words each\n")

    print("PART 1. How informative is a word? Its rarity decides.")
    print(f"{'word':<14}{'in how many chunks':>20}{'weight':>10}")
    for word in ["the", "disease", "leaf", "sugarcane", "mamba", "greenhouse"]:
        holding = chunks_holding(word, chunks)
        print(f"{word:<14}{holding:>20}{idf(word, chunks):>10.2f}")
    print("A word in every chunk is worth nothing. A word in three is worth a lot.\n")

    print("PART 2. Does saying it again help? Yes, less and less.")
    print(f"{'times said':>12}{'score':>10}")
    for count in [1, 2, 3, 10, 100, 1000]:
        print(f"{count:>12}{saturating(count, 300, 300.0):>10.2f}")
    print(f"The ceiling is k1 + 1 = {K1 + 1}, however often the word appears.\n")

    print("PART 3. Is the chunk just long?")
    print(f"{'chunk length':>14}{'score for one mention':>24}")
    for length in [75, 150, 300, 600]:
        print(f"{length:>14}{saturating(1, length, 300.0):>24.2f}")
    print("One mention in a short chunk beats one mention in a long one.\n")

    for query in [
        "sugarcane leaf disease detection",
        "the and of a to in",
        "mamba",
    ]:
        print(f'SEARCH "{query}"')
        for total, position in score(query, chunks)[:3]:
            paper, words = chunks[position]
            print(f"  {total:>6.2f}  {paper}  {' '.join(words[:12])}...")
        print()


if __name__ == "__main__":
    main()
