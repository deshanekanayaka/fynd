"""The arXiv category registry: arXiv's own name, and the shelf a student browses by.

Every value here is a real arXiv category. The names arXiv uses are the ones
published at https://arxiv.org/category_taxonomy, read off it on 25 December.
The counts in the comments come from the measurement in the 14 December entry:
the nine seed queries through fynd.arxiv returned 225 papers over 33 distinct
categories.
"""

from fynd import domains
from fynd.domains import (
    CATEGORY_TO_DOMAIN,
    OTHER,
    RESEARCH_DOMAINS,
    research_domain_for,
)


def test_the_category_a_crop_disease_paper_carries_becomes_computer_vision():
    # cs.CV came back nine times on each of the two crop disease queries.
    assert research_domain_for("cs.CV") == "computer vision"


def test_the_two_machine_learning_categories_share_one_shelf():
    # cs.LG 58 papers and stat.ML 11. A student reads both as the same thing,
    # and two buttons for one discipline splits the catalog for no reason.
    assert research_domain_for("cs.LG") == "machine learning"
    assert research_domain_for("stat.ML") == "machine learning"


def test_the_clinical_notes_query_categories_are_both_held():
    # cs.IR 10 and cs.CL 9 on that one query, which is the measurement that
    # said the label tracks the angle a query was written for.
    assert research_domain_for("cs.IR") == "information retrieval"
    assert research_domain_for("cs.CL") == "natural language processing"


def test_the_catch_all_statistics_categories_land_on_other():
    # The defect this catches: both were shelved as "time series and
    # forecasting", so a clinical trial design paper reached a student under a
    # name about time. arXiv calls stat.AP "Applications" and stat.ME
    # "Methodology", and neither word promises a subject. (25 December)
    assert research_domain_for("stat.AP") == OTHER
    assert research_domain_for("stat.ME") == OTHER


def test_the_signal_processing_category_is_its_own_shelf():
    # eess.SP was the only one of the three near a time series, so it keeps a
    # shelf and the other two do not.
    assert research_domain_for("eess.SP") == "signal processing"


def test_no_shelf_promises_time_series_any_more():
    # A shelf a student browses by has to hold what it says. Nothing left on
    # the list is about forecasting.
    assert "time series and forecasting" not in RESEARCH_DOMAINS


def test_a_category_nobody_mapped_lands_on_other():
    # q-bio.QM returned 7 papers on the crop disease queries. It is a real
    # category and it means nothing to a student, so it stays off the pages.
    assert research_domain_for("q-bio.QM") == OTHER
    assert research_domain_for("astro-ph.CO") == OTHER


def test_a_paper_from_a_source_with_no_taxonomy_lands_on_other():
    # arXiv is the only search service today. A later one with no categories
    # of its own must not stop a proposal being written.
    assert research_domain_for(None) == OTHER


def test_every_registry_row_carries_arxivs_own_name_and_a_reason():
    # The defect this catches: a shelf invented with nothing behind it. A row
    # with no arXiv name cannot be checked against the taxonomy, and a row
    # with no reason hides whether a grouping was a decision or a mistake.
    for row in domains.ARXIV_CATEGORIES:
        assert row.arxiv_name.strip() != ""
        assert row.shelf.strip() != ""
        assert row.reason.strip() != ""


def test_arxivs_own_words_are_kept_for_the_codes_the_list_reworded():
    # The three the 25 December entry found. Fynd's shelf is a familiar word
    # and arXiv's name is the fact, and the page has to be able to print both.
    assert domains.arxiv_name_for("cs.NE") == "Neural and Evolutionary Computing"
    assert domains.arxiv_name_for("cs.CR") == "Cryptography and Security"
    assert domains.arxiv_name_for("cs.CV") == "Computer Vision and Pattern Recognition"


def test_a_category_outside_the_registry_has_no_arxiv_name_here():
    # arXiv owns the words, so Fynd says nothing rather than guessing. The
    # page then prints the shelf alone.
    assert domains.arxiv_name_for("q-bio.QM") is None
    assert domains.arxiv_name_for(None) is None


def test_every_shelf_the_registry_can_produce_is_a_row_the_database_holds():
    # The failure this catches is a foreign key refusing a proposal at the
    # route step, after two paid calls have already been made for it.
    for shelf in CATEGORY_TO_DOMAIN.values():
        assert shelf in RESEARCH_DOMAINS
    assert OTHER in RESEARCH_DOMAINS


def test_no_category_sits_on_two_shelves():
    # One code in two rows of the registry would make the answer depend on the
    # order the dictionary was built in.
    codes = [row.code for row in domains.ARXIV_CATEGORIES]
    assert len(codes) == len(set(codes))
