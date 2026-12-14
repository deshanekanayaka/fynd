"""The mapping from an arXiv category to a research domain.

Every value here is a real arXiv category, and the counts in the comments come
from the measurement in the 14 December entry: the nine seed queries through
fynd.arxiv returned 225 papers over 33 distinct categories.
"""

from fynd.domains import (
    CATEGORY_TO_DOMAIN,
    CATEGORIES_THAT_EARN_EACH_DOMAIN,
    OTHER,
    RESEARCH_DOMAINS,
    research_domain_for,
)


def test_the_category_a_crop_disease_paper_carries_becomes_computer_vision():
    # cs.CV came back nine times on each of the two crop disease queries.
    assert research_domain_for("cs.CV") == "computer vision"


def test_the_two_machine_learning_categories_share_one_name():
    # cs.LG 58 papers and stat.ML 11. A student reads both as the same thing,
    # and two buttons for one discipline splits the catalog for no reason.
    assert research_domain_for("cs.LG") == "machine learning"
    assert research_domain_for("stat.ML") == "machine learning"


def test_the_clinical_notes_query_categories_are_both_held():
    # cs.IR 10 and cs.CL 9 on that one query, which is the measurement that
    # said the label tracks the angle a query was written for.
    assert research_domain_for("cs.IR") == "information retrieval"
    assert research_domain_for("cs.CL") == "natural language processing"


def test_the_statistics_categories_become_forecasting():
    # stat.AP was the largest category with no readable name, at 18 papers,
    # and it is the top answer for load forecasting.
    assert research_domain_for("stat.AP") == "time series and forecasting"


def test_a_category_nobody_mapped_lands_on_other():
    # q-bio.QM returned 7 papers on the crop disease queries. It is a real
    # category and it means nothing to a student, so it stays off the pages.
    assert research_domain_for("q-bio.QM") == OTHER
    assert research_domain_for("astro-ph.CO") == OTHER


def test_a_paper_from_a_source_with_no_taxonomy_lands_on_other():
    # arXiv is the only search service today. A later one with no categories
    # of its own must not stop a proposal being written.
    assert research_domain_for(None) == OTHER


def test_every_name_the_mapping_can_produce_is_a_row_the_database_holds():
    # The failure this catches is a foreign key refusing a proposal at the
    # route step, after two paid calls have already been made for it.
    for name in CATEGORY_TO_DOMAIN.values():
        assert name in RESEARCH_DOMAINS
    assert OTHER in RESEARCH_DOMAINS


def test_no_category_earns_two_names():
    # One category in two rows of the table would make the answer depend on
    # the order the dictionary was built in.
    seen = [
        category for _, categories in CATEGORIES_THAT_EARN_EACH_DOMAIN for category in categories
    ]
    assert len(seen) == len(set(seen))
