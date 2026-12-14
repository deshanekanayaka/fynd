"""The research domain list, and the arXiv category each name is earned by.

One rule governs this file: a research domain is a fact the code reads off the
paper, never a claim a model made. Every arXiv paper carries one primary
category, chosen by its own author at upload time, for example cs.CV. The
pipeline stores that category word for word and the table below turns it into
the name a student reads. (14 December)

The mapping and the seeded rows are built from the same table, so the list a
proposal points at and the list the pipeline can produce cannot disagree.

Where the twelve came from. The nine seed queries through fynd.arxiv returned
225 papers on 14 December, over 33 distinct categories, and these twelve hold
189 of them, which is 84 percent. The counts were cs.LG 58, cs.CL 37, cs.CV 28,
stat.AP 18, cs.IR 14, stat.ML 11, cs.AI 8, q-bio.QM 7 and cs.HC 3. The 28
November entry says the list reaches about twenty by being earned, so a name
that keeps appearing in the 'other' pile joins this table later.

The names are the plain words a student would say, which is why cs.CV is
"computer vision" and not arXiv's own "Computer Vision and Pattern Recognition".
"""

# The name every category outside the mapping lands on. It is a row like any
# other, because proposals.research_domain is a foreign key and a fallback the
# key refuses is no fallback at all.
OTHER = "other"

# Readable name, then the categories that earn it. Three rows group more than
# one category, and each one groups what a student reads as one discipline.
CATEGORIES_THAT_EARN_EACH_DOMAIN = (
    ("machine learning", ("cs.LG", "stat.ML", "cs.NE")),
    ("natural language processing", ("cs.CL",)),
    # eess.IV is images under electrical engineering rather than computer
    # science, and a student filtering for vision wants those papers too.
    ("computer vision", ("cs.CV", "eess.IV")),
    ("information retrieval", ("cs.IR",)),
    # stat.AP was the largest category with no readable name, and all three of
    # these arrive on the energy queries.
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
RESEARCH_DOMAINS = tuple(
    name for name, _ in CATEGORIES_THAT_EARN_EACH_DOMAIN
) + (OTHER,)

# The lookup the pipeline reads, built from the table above so that no category
# can be mapped to a name the database does not hold.
CATEGORY_TO_DOMAIN = {
    category: name
    for name, categories in CATEGORIES_THAT_EARN_EACH_DOMAIN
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
