"""One row per arXiv category: arXiv's own name for it, and the shelf a
student browses by.

One rule governs this file: arXiv owns the code and the words beside it, and
Fynd owns only the shelf. The code and arXiv's name are facts read off the
paper and are never reworded. A shelf is a decision, so every row says in one
sentence why that code sits on that shelf. A row cannot hold a shelf without
both. (25 December)

Every lookup below is worked out from the one tuple of rows, so the shelf a
proposal points at, the shelf list fynd.seed writes and the name the page
prints cannot disagree.

Where the rows came from. The nine seed queries through fynd.arxiv returned
225 papers on 14 December, over 33 distinct categories, and these fifteen
codes hold the ones a student would browse for. The counts were cs.LG 58,
cs.CL 37, cs.CV 28, stat.AP 18, cs.IR 14, stat.ML 11, cs.AI 8, q-bio.QM 7 and
cs.HC 3. The 28 November entry says the list reaches about twenty by being
earned, so a code that keeps appearing in the 'other' pile joins these rows
later.

The arXiv names were read off https://arxiv.org/category_taxonomy on
25 December.
"""

import dataclasses

# The shelf every category outside the rows lands on. It is a row of
# research_domains like any other, because proposals.research_domain is a
# foreign key and a fallback the key refuses is no fallback at all.
OTHER = "other"


@dataclasses.dataclass(frozen=True)
class ArxivCategory:
    """One arXiv category, and the shelf Fynd files it under.

    Frozen, because the code and the name are arXiv's and nothing in a run may
    edit them. The reason rides in the record rather than in a comment, so a
    shelf added without one is caught by a test and not by a reviewer's eye.
    """

    code: str
    # arXiv's own words for the code, exactly as the taxonomy page prints
    # them. This is what the idea page shows under the shelf.
    arxiv_name: str
    # The familiar word a student browses by, which is what a proposal stores.
    shelf: str
    # Why this code sits on that shelf. Plainest for the rows where the shelf
    # is not arXiv's name shortened, because those are the groupings.
    reason: str


# Fifteen codes, twelve shelves. Three shelves carry more than one code, and
# each of those three groupings is a decision with its reason beside it.
ARXIV_CATEGORIES = (
    ArxivCategory(
        "cs.LG",
        "Machine Learning",
        "machine learning",
        "arXiv's own name, and the word a student says.",
    ),
    ArxivCategory(
        "stat.ML",
        "Machine Learning",
        "machine learning",
        "The statistics half of the same field, under arXiv's same name.",
    ),
    ArxivCategory(
        "cs.NE",
        "Neural and Evolutionary Computing",
        "machine learning",
        "A grouping: a student looking for this work says machine learning.",
    ),
    ArxivCategory(
        "cs.CL",
        "Computation and Language",
        "natural language processing",
        "The field's familiar name for what arXiv calls computation and "
        "language.",
    ),
    ArxivCategory(
        "cs.CV",
        "Computer Vision and Pattern Recognition",
        "computer vision",
        "arXiv's name shortened to the half a student browses by.",
    ),
    ArxivCategory(
        "eess.IV",
        "Image and Video Processing",
        "computer vision",
        "A grouping: a student hunting vision wants medical images too.",
    ),
    ArxivCategory(
        "cs.IR",
        "Information Retrieval",
        "information retrieval",
        "arXiv's own name, and the word a student says.",
    ),
    ArxivCategory(
        "eess.SP",
        "Signal Processing",
        "signal processing",
        "arXiv's own name, and its own shelf since 25 December.",
    ),
    ArxivCategory(
        "cs.AI",
        "Artificial Intelligence",
        "artificial intelligence",
        "arXiv's own name, and the word a student says.",
    ),
    ArxivCategory(
        "cs.MA",
        "Multiagent Systems",
        "multi-agent systems",
        "arXiv's own name, hyphenated the way the field writes it.",
    ),
    ArxivCategory(
        "cs.HC",
        "Human-Computer Interaction",
        "human-computer interaction",
        "arXiv's own name, and the word a student says.",
    ),
    ArxivCategory(
        "cs.SE",
        "Software Engineering",
        "software engineering",
        "arXiv's own name, and the word a student says.",
    ),
    ArxivCategory(
        "cs.CR",
        "Cryptography and Security",
        "security and privacy",
        "A grouping: a student says security and privacy, and cryptography is "
        "one part of it.",
    ),
    ArxivCategory(
        "cs.DB",
        "Databases",
        "databases and data management",
        "arXiv's name widened, because the shelf also holds the data work "
        "around a database.",
    ),
    ArxivCategory(
        "cs.DC",
        "Distributed, Parallel, and Cluster Computing",
        "distributed computing",
        "arXiv's name shortened to the half a student browses by.",
    ),
)

# Every shelf a proposal may carry, which is what fynd.seed writes. In the
# order of the rows, with each shelf kept once, because three shelves carry
# more than one code.
RESEARCH_DOMAINS = tuple(
    dict.fromkeys(row.shelf for row in ARXIV_CATEGORIES)
) + (OTHER,)

# The lookup the pipeline reads, built from the rows above so that no code can
# reach a shelf the database does not hold.
CATEGORY_TO_DOMAIN = {row.code: row.shelf for row in ARXIV_CATEGORIES}

# The second lookup the pages read. Separate from the one above because the
# answers are different kinds of thing: a missing shelf falls back to 'other'
# and a missing name stays missing, since inventing arXiv's words is the
# defect this file exists to stop.
CATEGORY_TO_ARXIV_NAME = {row.code: row.arxiv_name for row in ARXIV_CATEGORIES}


def research_domain_for(category: str | None) -> str:
    """Name the shelf one arXiv category sits on.

    Args:
        category: The paper's primary arXiv category, for example "cs.CV".
            None for a paper from a source that publishes no taxonomy.

    Returns:
        The shelf, or OTHER for a category these rows do not hold. Never
        raises, because an unknown category is a fact about the world and not
        a fault in Fynd. The run counts it instead, so the rows earn their
        next shelf from evidence.
    """
    if category is None:
        return OTHER
    return CATEGORY_TO_DOMAIN.get(category, OTHER)


def arxiv_name_for(category: str | None) -> str | None:
    """Give arXiv's own words for one arXiv category.

    Args:
        category: The paper's primary arXiv category, for example "cs.CL".
            None for a paper from a source that publishes no taxonomy.

    Returns:
        arXiv's name for the code, or None when these rows do not hold it.
        None and not a guess: arXiv owns these words, so a page that cannot
        prove the name says nothing instead. Never raises.
    """
    if category is None:
        return None
    return CATEGORY_TO_ARXIV_NAME.get(category)
