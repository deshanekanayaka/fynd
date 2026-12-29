"""The real paper search, against saved answers rather than the network.

Every test here hands the adapter its own fetch function, so the suite stays
offline and gives the same answer every time.
"""

import pytest

from fynd.arxiv import ArxivPaperSearch

ANSWER = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2610.04456v1</id>
    <published>2026-10-05T17:21:00Z</published>
    <title>Crop disease detection across three regions</title>
    <summary>We test whether a detector holds outside its training region.</summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
    <arxiv:primary_category term="cs.CV" scheme="http://arxiv.org/schemas/atom"/>
    <category term="cs.CV" scheme="http://arxiv.org/schemas/atom"/>
    <category term="cs.LG" scheme="http://arxiv.org/schemas/atom"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/1904.00001v2</id>
    <published>2019-04-01T09:00:00Z</published>
    <title>An older paper nobody asked for</title>
    <summary>Published before the window the run asked for.</summary>
    <author><name>Grace Hopper</name></author>
    <arxiv:primary_category term="cs.LG" scheme="http://arxiv.org/schemas/atom"/>
  </entry>
</feed>
"""

# The same feed with the category tag taken out, which is what a changed arXiv
# would look like.
ANSWER_WITH_NO_CATEGORY = ANSWER.replace(
    '<arxiv:primary_category term="cs.CV" scheme="http://arxiv.org/schemas/atom"/>',
    "",
)


class SavedAnswer:
    """A fetch function that counts how often it was asked."""

    def __init__(self, body: str = ANSWER):
        self.body = body
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        self.calls.append(url)
        return self.body


def test_a_paper_carries_the_five_fields_the_pipeline_needs(tmp_path):
    fetch = SavedAnswer()
    papers = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search("crop disease", 2022)

    assert len(papers) == 1
    paper = papers[0]
    # The version is cut off, so v1 and v2 are one paper.
    assert paper.source_id == "2610.04456"
    assert paper.title == "Crop disease detection across three regions"
    assert paper.authors == ("Ada Lovelace", "Alan Turing")
    assert paper.year == 2026
    assert paper.url == "https://arxiv.org/abs/2610.04456"
    # The primary category, and not the second one the paper also lists. The
    # research domain is read off this, so the wrong one of the two would put
    # a vision paper under machine learning. (14 December)
    assert paper.category == "cs.CV"


def test_a_feed_that_stopped_carrying_a_category_still_yields_the_paper(tmp_path):
    # A paper with no category still states a gap and is still worth reading.
    # Its proposal lands on 'other' and the run counts it.
    fetch = SavedAnswer(ANSWER_WITH_NO_CATEGORY)
    papers = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search(
        "crop disease", 2022
    )

    assert len(papers) == 1
    assert papers[0].category is None


def test_a_paper_carries_the_abstract_arxiv_sent(tmp_path):
    # Until issue 66 the summary tag was read past and thrown away, so the
    # field screen had nothing but a title to read.
    fetch = SavedAnswer()

    [paper] = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search(
        "crop disease", 2022
    )

    assert paper.abstract == (
        "We test whether a detector holds outside its training region."
    )


def test_a_feed_that_carries_no_summary_still_yields_the_paper(tmp_path):
    # A paper with no abstract is still worth something: the screen asks
    # about its title alone and says so in its reason.
    fetch = SavedAnswer(
        ANSWER.replace(
            "<summary>We test whether a detector holds outside its training "
            "region.</summary>",
            "",
        )
    )

    [paper] = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search(
        "crop disease", 2022
    )

    assert paper.abstract is None
    assert paper.title == "Crop disease detection across three regions"


def test_a_paper_older_than_the_window_is_dropped(tmp_path):
    """arXiv sorts by date and does not promise the window, so Fynd checks."""
    papers = ArxivPaperSearch(tmp_path, read_url=SavedAnswer(), pause_seconds=0).search("crop disease", 2022)

    assert [paper.year for paper in papers] == [2026]


def test_the_same_search_twice_asks_arxiv_once(tmp_path):
    fetch = SavedAnswer()
    search = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0)

    first = search.search("crop disease", 2022)
    second = search.search("crop disease", 2022)

    assert first == second
    assert len(fetch.calls) == 1


def test_a_different_search_is_not_served_from_the_first_answer(tmp_path):
    fetch = SavedAnswer()
    search = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0)

    search.search("crop disease", 2022)
    search.search("household energy forecasting", 2022)

    assert len(fetch.calls) == 2


def test_the_query_and_the_window_reach_arxiv(tmp_path):
    fetch = SavedAnswer()

    ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search("crop disease", 2022)

    [url] = fetch.calls
    assert "crop+disease" in url
    assert "submittedDate%3A%5B20220101" in url


def test_an_answer_that_is_not_a_feed_says_so(tmp_path):
    fetch = SavedAnswer("<html><body>arXiv is down</body></html>")

    with pytest.raises(ValueError, match="not an arXiv feed"):
        ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search("crop disease", 2022)


def test_an_answer_that_is_not_a_feed_is_not_kept(tmp_path):
    """A saved error page would be served for ever, and never asked again."""
    fetch = SavedAnswer("<html><body>arXiv is down</body></html>")
    search = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0)

    for _ in range(2):
        with pytest.raises(ValueError):
            search.search("crop disease", 2022)

    assert list(tmp_path.glob("*.xml")) == []
    assert len(fetch.calls) == 2


def test_the_same_paper_at_two_versions_keeps_one_id(tmp_path):
    second_version = ANSWER.replace("2610.04456v1", "2610.04456v2")
    fetch = SavedAnswer(second_version)

    [paper] = ArxivPaperSearch(tmp_path, read_url=fetch, pause_seconds=0).search(
        "crop disease", 2022
    )

    assert paper.source_id == "2610.04456"
