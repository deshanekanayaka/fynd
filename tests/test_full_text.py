"""Reading the words of a paper, against saved pages rather than the network.

Every test hands the adapter its own fetch function, so the suite stays
offline and gives the same answer every time.
"""

import urllib.error

import pytest

from fynd.adapters import Paper
from fynd.fulltext import ARXIV_HTML, ArxivFullText

PAPER = Paper(
    source_id="2610.04456",
    title="Crop disease detection across three regions",
    authors=("Ada Lovelace",),
    year=2026,
    url="https://arxiv.org/abs/2610.04456",
)

# The shape arXiv's readable version has: one article, sections of class
# ltx_section, and a bibliography at the end that is not part of the paper.
PAGE = """<!DOCTYPE html>
<html><head><title>Crop disease</title>
<style>.ltx_page { color: red; }</style></head>
<body>
<nav class="ltx_page_navbar">Skip to main content</nav>
<article>
  <div class="ltx_abstract"><p>We test a detector outside its training region.</p></div>
  <section class="ltx_section"><h2>1 Introduction</h2>
    <p>Yield loss is <math alttext="x^2"><mrow>x</mrow></math> large in three regions.</p>
  </section>
  <section class="ltx_section"><h2>5 Conclusion</h2>
    <p>Future work should test whether these methods hold across regions.</p>
  </section>
  <section class="ltx_bibliography"><h2>References</h2>
    <p>Turing, A. Computing machinery. 1950.</p>
  </section>
</article>
<script>console.log("tracking");</script>
</body></html>
"""


class SavedPage:
    """A fetch function that counts how often it was asked, and can fail."""

    def __init__(self, body: str = PAGE, raises: Exception | None = None):
        self.body = body
        self.raises = raises
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        self.calls.append(url)
        if self.raises is not None and len(self.calls) <= self.fail_times:
            raise self.raises
        return self.body

    fail_times = 0


def read(tmp_path, fetch) -> object:
    return ArxivFullText(tmp_path, read_url=fetch, pause_seconds=0).fetch(PAPER)


def test_the_body_of_the_paper_comes_back(tmp_path):
    result = read(tmp_path, SavedPage())

    assert "Future work should test whether these methods hold" in result.text
    assert "We test a detector outside its training region." in result.text


def test_the_route_and_the_address_are_recorded(tmp_path):
    result = read(tmp_path, SavedPage())

    assert result.route == "arxiv html"
    assert result.source_url == ARXIV_HTML.format(source_id="2610.04456")


def test_the_references_and_the_page_furniture_are_left_out(tmp_path):
    result = read(tmp_path, SavedPage())

    # A reference list is not the paper, and a gap sentence found in one
    # would quote another author's title back at the student.
    assert "Computing machinery" not in result.text
    assert "Skip to main content" not in result.text
    assert "console.log" not in result.text
    assert "color: red" not in result.text


def test_a_paper_with_no_readable_version_comes_back_empty(tmp_path):
    missing = urllib.error.HTTPError(
        "https://arxiv.org/html/2610.04456", 404, "Not Found", {}, None
    )
    fetch = SavedPage(raises=missing)
    fetch.fail_times = 10

    assert read(tmp_path, fetch) is None
    # One try only. A missing paper is missing, so asking again is waste.
    assert len(fetch.calls) == 1


def test_a_server_that_is_too_busy_is_asked_again(tmp_path):
    busy = urllib.error.HTTPError(
        "https://arxiv.org/html/2610.04456", 429, "Too Many Requests", {}, None
    )
    fetch = SavedPage(raises=busy)
    fetch.fail_times = 2

    result = read(tmp_path, fetch)

    assert result is not None
    assert len(fetch.calls) == 3


def test_a_refusal_is_never_mistaken_for_a_missing_paper(tmp_path):
    """403 is a fact about the asker, and would settle 20 papers for 90 days."""
    refused = urllib.error.HTTPError(
        "https://arxiv.org/html/2610.04456", 403, "Forbidden", {}, None
    )
    fetch = SavedPage(raises=refused)
    fetch.fail_times = 10

    with pytest.raises(urllib.error.HTTPError):
        read(tmp_path, fetch)


def test_a_timeout_is_tried_again_and_then_handed_on(tmp_path):
    """A timeout raises no HTTPError, so it used to escape and kill the run."""
    fetch = SavedPage(raises=TimeoutError("the read timed out"))
    fetch.fail_times = 2

    assert read(tmp_path, fetch) is not None
    assert len(fetch.calls) == 3

    # Its own folder, because the paper above is now cached under this URL.
    gives_up = SavedPage(raises=urllib.error.URLError("connection refused"))
    gives_up.fail_times = 10
    with pytest.raises(urllib.error.URLError):
        read(tmp_path / "second", gives_up)


def test_a_picture_in_the_references_does_not_eat_the_appendix(tmp_path):
    """A tag that never closes used to leave the reader stuck in the skip."""
    page = PAGE.replace(
        "<p>Turing, A. Computing machinery. 1950.</p>",
        '<p>Turing, A. <img src="x.png"> Computing machinery. 1950.</p>',
    ).replace(
        "</article>",
        '<section class="ltx_section"><h2>Appendix</h2>'
        "<p>The appendix sentence that matters.</p></section></article>",
    )

    result = read(tmp_path, SavedPage(page))

    assert "The appendix sentence that matters." in result.text
    assert "Computing machinery" not in result.text


def test_a_server_that_stays_busy_gives_up_and_says_so(tmp_path):
    busy = urllib.error.HTTPError(
        "https://arxiv.org/html/2610.04456", 503, "Service Unavailable", {}, None
    )
    fetch = SavedPage(raises=busy)
    fetch.fail_times = 10

    # Not None, because a busy server is not a missing paper, and the caller
    # must be able to tell those apart.
    with pytest.raises(urllib.error.HTTPError):
        read(tmp_path, fetch)


def test_the_same_paper_twice_asks_arxiv_once(tmp_path):
    fetch = SavedPage()
    adapter = ArxivFullText(tmp_path, read_url=fetch, pause_seconds=0)

    first = adapter.fetch(PAPER)
    second = adapter.fetch(PAPER)

    assert first == second
    assert len(fetch.calls) == 1


def test_a_page_with_no_article_is_not_kept(tmp_path):
    """arXiv serving a holding page must not poison the folder."""
    fetch = SavedPage("<html><body><p>arXiv is down for maintenance</p></body></html>")
    adapter = ArxivFullText(tmp_path, read_url=fetch, pause_seconds=0)

    assert adapter.fetch(PAPER) is None
    assert adapter.fetch(PAPER) is None
    assert list(tmp_path.glob("*")) == []
    assert len(fetch.calls) == 2
