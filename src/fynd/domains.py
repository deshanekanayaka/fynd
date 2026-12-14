"""The research domain list, and the arXiv category each name is earned by.

One rule governs this file: a research domain is a fact the code reads off the
paper, never a claim a model made. Every arXiv paper carries one primary
category, chosen by its own author at upload time, for example cs.CV. The
pipeline stores that category word for word and the mapping below turns it into
the name a student reads. (14 December)

The mapping and the seeded rows come from the same table here, so the list a
proposal points at and the list the pipeline can produce cannot disagree.
"""

# The name every category outside the mapping lands on. It is a row like any
# other, because proposals.research_domain is a foreign key and a fallback the
# key refuses is no fallback at all.
OTHER = "other"

# Readable name, then the arXiv categories that earn it. The names are the
# plain words a student would say, which is why cs.CV is "computer vision" and
# not arXiv's own "Computer Vision and Pattern Recognition".
#
# The twelve were chosen against a measurement, not a taxonomy. The nine seed
# queries through fynd.arxiv on 14 December returned 225 papers over 33
# distinct categories, and these twelve hold 189 of them, which is 84 percent.
# The 28 November entry says the list reaches about twenty by being earned, so
# a name that keeps appearing in the 'other' pile joins this table later.
NAMES_AND_CATEGORIES = (
    # cs.LG 58 papers and stat.ML 11, the two largest of the measured set.
    # cs.NE joins them because a student reads both as machine learning.
    ("machine learning", ("cs.LG", "stat.ML", "cs.NE")),
    ("natural language processing", ("cs.CL",)),
    # eess.IV is images under electrical engineering rather than computer
    # science, and a student filtering for vision wants those papers too.
    ("computer vision", ("cs.CV", "eess.IV")),
    ("information retrieval", ("cs.IR",)),
    # stat.AP 18, stat.ME 3 and eess.SP 3. stat.AP was the largest category
    # with no readable name, and all three arrive on the forecasting queries.
    ("time series and forecasting", ("stat.AP", "stat.ME", "eess.SP")),
    ("artificial intelligence", ("cs.AI",)),
    ("multi-agent systems", ("cs.MA",)),
    ("human-computer interaction", ("cs.HC",)),
    ("software engineering", ("cs.SE",)),
    ("security and privacy", ("cs.CR",)),
    ("databases and data management", ("cs.DB",)),
    ("distributed computing", ("cs.DC",)),
)

# Every name a proposal may carry, which is what fynd.seed writes.
RESEARCH_DOMAINS = tuple(name for name, _ in NAMES_AND_CATEGORIES) + (OTHER,)

# The lookup the pipeline uses, built from the table above so that no category
# can be mapped to a name the database does not hold.
CATEGORY_TO_DOMAIN = {
    category: name
    for name, categories in NAMES_AND_CATEGORIES
    for category in categories
}


def research_domain_for(category: str | None) -> str:
    """Name the research domain one arXiv category earns.

    Args:
        category: The paper's primary arXiv category, for example "cs.CV".
            Empty for a paper from a source that publishes no taxonomy.

    Returns:
        The readable name, or OTHER for a category this list does not hold.
        Never raises, because an unknown category is a fact about the world
        and not a fault in Fynd. The run counts it instead, so the mapping
        earns its next name from evidence.
    """
    if category is None:
        return OTHER
    return CATEGORY_TO_DOMAIN.get(category, OTHER)
