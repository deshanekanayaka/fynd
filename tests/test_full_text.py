"""Reading the words of a paper, against saved pages rather than the network.

Every test hands the adapter its own fetch function, so the suite stays
offline and gives the same answer every time.
"""

import dataclasses
import io
import urllib.error

import pytest

from fynd import fulltext, quotes
from fynd.adapters import FullTextResult, Paper, Section
from fynd.checks import title_is_in
from fynd.fulltext import ARXIV_HTML, ArxivFullText
from fynd.quotes import join_sections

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


# ---------------------------------------------------------------------------
# Route two, three and four of issue 6: the paper arXiv holds only as a PDF.
# Measured on 7 December: arXiv's HTML rendering read 23 of 30 agriculture
# papers, and every one of the seven failures was published before 2024,
# because that rendering is a recent arXiv feature. These routes are how a
# paper older than that is read.
# ---------------------------------------------------------------------------

# What OpenAlex answers for one paper: the same title, a PubMed Central id,
# and the free copy it knows about.
WORK = """
{"results": [{
  "title": "Crop disease detection across three regions",
  "ids": {"pmcid": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7654321"},
  "best_oa_location": {
    "pdf_url": "https://repository.example.edu/crop.pdf",
    "landing_page_url": "https://repository.example.edu/crop"
  }
}]}
"""

# The shape PubMed Central answers in: the abstract sits in the front matter,
# the paper in the body, and the reference list is not the paper.
JATS = """<?xml version="1.0"?>
<pmc-articleset><article>
  <front><article-meta>
    <abstract><p>We test a detector outside its training region.</p></abstract>
  </article-meta></front>
  <body>
    <sec><title>Introduction</title>
      <p>Yield loss is large in three regions <xref ref-type="bibr">[4]</xref> today.</p>
    </sec>
    <sec><title>Conclusion</title>
      <p>Future work should test whether these methods hold across regions.</p>
    </sec>
  </body>
  <back><ref-list><ref><mixed-citation>Turing, A. Computing machinery. 1950.
  </mixed-citation></ref></ref-list></back>
</article></pmc-articleset>
"""


def minimal_pdf(lines: list[str]) -> bytes:
    """Build the smallest PDF that holds the given lines of words.

    A real PDF keeps its text inside a stream, and the parser has to be given
    one, so the test writes the five objects a one page document needs rather
    than keeping a binary file in the repository.
    """
    drawn = "BT /F1 12 Tf 72 720 Td 14 TL\n"
    for line in lines:
        drawn += f"({line}) Tj T*\n"
    drawn += "ET"
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(drawn)} >>\nstream\n{drawn}\nendstream",
    ]
    out = io.StringIO()
    out.write("%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(out.tell())
        out.write(f"{number} 0 obj\n{body}\nendobj\n")
    table = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n")
    for offset in offsets:
        out.write(f"{offset:010d} 00000 n \n")
    out.write(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{table}\n%%EOF\n"
    )
    return out.getvalue().encode("latin-1")


# A paper that reads as a paper and not as a scanned page: long enough to
# carry a discussion, which is where a gap sentence lives.
PDF_LINES = ["Future work should test whether these methods hold."] * 20


class SavedFile:
    """A fetch function for bytes, which is what a PDF arrives as."""

    def __init__(self, body: bytes, raises: Exception | None = None):
        self.body = body
        self.raises = raises
        self.calls: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.calls.append(url)
        if self.raises is not None:
            raise self.raises
        return self.body


def lookup(tmp_path, answer: str = WORK) -> fulltext.OpenAlexLookup:
    return fulltext.OpenAlexLookup(
        tmp_path / "openalex", read_url=SavedPage(answer), pause_seconds=0
    )


def test_openalex_names_the_pmc_copy_and_the_free_copy(tmp_path):
    copy = lookup(tmp_path).about(PAPER)

    assert copy.pmc_id == "PMC7654321"
    assert copy.pdf_url == "https://repository.example.edu/crop.pdf"


def test_another_paper_with_a_near_title_is_never_read_as_this_one(tmp_path):
    """A title search answers with the closest paper, which is not always ours."""
    other = WORK.replace(
        "Crop disease detection across three regions",
        "Crop disease detection across seventeen regions",
    )

    assert lookup(tmp_path, other).about(PAPER) is None


def test_a_paper_openalex_does_not_hold_has_no_free_copy(tmp_path):
    assert lookup(tmp_path, '{"results": []}').about(PAPER) is None


def test_a_paper_with_no_open_copy_at_all(tmp_path):
    closed = WORK.replace('"best_oa_location": {', '"best_oa_location": null, "_": {')

    copy = lookup(tmp_path, closed).about(PAPER)

    assert copy.pdf_url is None


def test_the_same_paper_asks_openalex_once(tmp_path):
    page = SavedPage(WORK)
    once = fulltext.OpenAlexLookup(tmp_path, read_url=page, pause_seconds=0)

    assert once.about(PAPER) == once.about(PAPER)
    assert len(page.calls) == 1


def test_the_pubmed_central_copy_is_read_from_its_xml(tmp_path):
    route = fulltext.PubMedCentralFullText(
        tmp_path, lookup(tmp_path), read_url=SavedPage(JATS), pause_seconds=0
    )

    result = route.fetch(PAPER)

    assert "Future work should test whether these methods hold" in result.text
    assert "We test a detector outside its training region." in result.text
    assert result.route == "pubmed central xml"
    # The headings come through, because a quote stores the section it sat in.
    assert "Conclusion" in result.text


def test_the_reference_list_is_left_out_of_the_xml(tmp_path):
    route = fulltext.PubMedCentralFullText(
        tmp_path, lookup(tmp_path), read_url=SavedPage(JATS), pause_seconds=0
    )

    result = route.fetch(PAPER)

    assert "Computing machinery" not in result.text
    # The citation marker goes, and the words after it stay.
    assert "[4]" not in result.text
    assert "in three regions today." in result.text


def test_a_paper_with_no_pubmed_central_copy_skips_the_route(tmp_path):
    no_pmc = WORK.replace('"pmcid": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7654321"', '"doi": "x"')
    page = SavedPage(JATS)
    route = fulltext.PubMedCentralFullText(
        tmp_path, lookup(tmp_path, no_pmc), read_url=page, pause_seconds=0
    )

    assert route.fetch(PAPER) is None
    # Nothing was asked of PubMed Central, because there is nothing to ask for.
    assert page.calls == []


def free_copy_route(tmp_path, found, read_bytes) -> fulltext.PdfFullText:
    return fulltext.PdfFullText(
        tmp_path,
        fulltext.free_copy(found),
        fulltext.COPY_ROUTE,
        read_bytes=read_bytes,
        pause_seconds=0,
    )


def test_the_free_copy_is_read_with_a_parser(tmp_path):
    route = free_copy_route(
        tmp_path, lookup(tmp_path), SavedFile(minimal_pdf(PDF_LINES))
    )

    result = route.fetch(PAPER)

    assert "Future work should test whether these methods hold." in result.text
    assert result.route == "repository pdf"
    assert result.source_url == "https://repository.example.edu/crop.pdf"


def test_a_scanned_page_with_no_words_in_it_is_not_a_read(tmp_path):
    """A picture of a paper parses to a few characters and no discussion."""
    route = free_copy_route(
        tmp_path, lookup(tmp_path), SavedFile(minimal_pdf(["Figure 1."]))
    )

    assert route.fetch(PAPER) is None


def test_something_that_is_not_a_pdf_is_not_a_read(tmp_path):
    """A repository serving an error page under a .pdf address."""
    route = free_copy_route(
        tmp_path,
        lookup(tmp_path),
        SavedFile(b"<html><body>Sign in to continue</body></html>"),
    )

    assert route.fetch(PAPER) is None


def test_a_paper_with_no_free_copy_skips_the_parser(tmp_path):
    closed = WORK.replace('"best_oa_location": {', '"best_oa_location": null, "_": {')
    read_bytes = SavedFile(minimal_pdf(PDF_LINES))
    route = free_copy_route(tmp_path, lookup(tmp_path, closed), read_bytes)

    assert route.fetch(PAPER) is None
    assert read_bytes.calls == []


class Route:
    """A route that answers however the test needs it to."""

    def __init__(self, result=None, raises: Exception | None = None):
        self.result = result
        self.raises = raises
        self.calls = 0

    def fetch(self, paper):
        self.calls += 1
        if self.raises is not None:
            raise self.raises
        return self.result


READ = FullTextResult(
    sections=(Section(heading=None, text="the words"),),
    route="second",
    source_url="https://x",
)


def test_the_second_route_reads_what_the_first_could_not():
    first, second = Route(), Route(READ)

    assert fulltext.FirstRouteThatReads([first, second]).fetch(PAPER) == READ
    assert first.calls == 1


def test_a_route_that_reads_the_paper_stops_the_chain():
    first, second = Route(READ), Route(READ)

    fulltext.FirstRouteThatReads([first, second]).fetch(PAPER)

    assert second.calls == 0


def test_no_route_reads_it_and_the_paper_is_unreadable():
    chain = fulltext.FirstRouteThatReads([Route(), Route()])

    assert chain.fetch(PAPER) is None


def test_a_route_that_could_not_be_reached_does_not_stop_the_next_one():
    """One service being down must not settle a paper for ninety days."""
    down = Route(raises=urllib.error.URLError("connection refused"))
    chain = fulltext.FirstRouteThatReads([down, Route(READ)])

    assert chain.fetch(PAPER) == READ


def test_a_paper_whose_every_route_was_unreachable_is_handed_on():
    down = Route(raises=urllib.error.URLError("connection refused"))
    chain = fulltext.FirstRouteThatReads([down, Route()])

    # Not None: nothing was learned about the paper, so the caller leaves its
    # outcome alone and a later run starts it again.
    with pytest.raises(urllib.error.URLError):
        chain.fetch(PAPER)


def test_a_pdf_among_the_other_copies_is_still_found(tmp_path):
    """Measured on 8 December: the best copy often has a page and no PDF."""
    page_only = """
    {"results": [{
      "title": "Crop disease detection across three regions",
      "ids": {},
      "best_oa_location": {"pdf_url": null, "landing_page_url": "https://x.edu/c"},
      "locations": [
        {"is_oa": true, "pdf_url": null, "landing_page_url": "https://x.edu/c"},
        {"is_oa": true, "pdf_url": "https://other.edu/crop.pdf"}
      ]
    }]}
    """

    copy = lookup(tmp_path, page_only).about(PAPER)

    assert copy.pdf_url == "https://other.edu/crop.pdf"


def test_arxivs_own_pdf_is_asked_for_with_no_lookup_at_all(tmp_path):
    """The route that catches the papers the HTML rendering is too new for."""
    read_bytes = SavedFile(minimal_pdf(PDF_LINES))
    route = fulltext.PdfFullText(
        tmp_path,
        fulltext.arxiv_pdf,
        fulltext.ARXIV_PDF_ROUTE,
        read_bytes=read_bytes,
        pause_seconds=0,
    )

    result = route.fetch(PAPER)

    assert result.route == "arxiv pdf"
    assert read_bytes.calls == ["https://arxiv.org/pdf/2610.04456"]


def test_a_copy_that_is_not_free_is_never_fetched(tmp_path):
    """Fynd has no licence to keep it, and the fetch lands on a sign-in page."""
    paywalled = """
    {"results": [{
      "title": "Crop disease detection across three regions",
      "ids": {},
      "best_oa_location": null,
      "locations": [{"is_oa": false, "pdf_url": "https://journal.example/paid.pdf"}]
    }]}
    """

    assert lookup(tmp_path, paywalled).about(PAPER).pdf_url is None


def test_a_title_in_another_script_matches_nothing_rather_than_anything(tmp_path):
    """No words to search for means every answer would look like a match."""
    japanese = dataclasses.replace(PAPER, title="作物病害の検出")
    page = SavedPage(WORK)

    assert fulltext.OpenAlexLookup(
        tmp_path, read_url=page, pause_seconds=0
    ).about(japanese) is None
    # OpenAlex was never asked, because there was nothing to ask it.
    assert page.calls == []


def test_a_saved_answer_that_turned_bad_skips_the_paper(tmp_path):
    """A file cut short by a full disk used to kill the whole run."""
    found = lookup(tmp_path)
    assert found.about(PAPER) is not None

    for saved in (tmp_path / "openalex").glob("*.json"):
        saved.write_text("<html>502 Bad Gateway</html>", encoding="utf-8")

    assert found.about(PAPER) is None


def test_the_reviewers_report_is_not_the_paper(tmp_path):
    """A PubMed Central record carries the peer review as a sub-article."""
    reviewed = JATS.replace(
        "</article></pmc-articleset>",
        "<sub-article><front-stub>"
        "<abstract><p>The reviewer summary.</p></abstract></front-stub>"
        "<body><p>I recommend rejection of this manuscript.</p></body>"
        "</sub-article></article></pmc-articleset>",
    )
    route = fulltext.PubMedCentralFullText(
        tmp_path, lookup(tmp_path), read_url=SavedPage(reviewed), pause_seconds=0
    )

    result = route.fetch(PAPER)

    assert "Future work should test whether these methods hold" in result.text
    assert "recommend rejection" not in result.text
    assert "The reviewer summary" not in result.text


def test_a_pubmed_paper_carries_its_own_title(tmp_path):
    """Check 3 of issue 8 looks for the recorded title in the words a route
    read, so a route that leaves the title out drops every paper it reads."""
    sections = fulltext.read_jats(
        "<article><front><article-meta><title-group>"
        "<article-title>Crop disease detection in three fields</article-title>"
        "</title-group></article-meta></front><body>"
        "<sec><title>Conclusion</title><p>Future work is needed.</p></sec>"
        "</body></article>"
    )

    # The title page of the paper, which carries no heading because a title is
    # not a section.
    assert sections[0] == Section(
        heading=None, text="Crop disease detection in three fields"
    )
    assert title_is_in(
        "Crop disease detection in three fields",
        join_sections(
            tuple((section.heading, section.text) for section in sections)
        )[0],
    )


def test_a_record_that_is_only_a_reviewers_report_is_no_paper(tmp_path):
    """The peer review alone used to come back as the whole paper."""
    review_only = """<?xml version="1.0"?>
    <pmc-articleset><article>
      <front><article-meta><title-group><article-title>A paper</article-title>
      </title-group></article-meta></front>
      <sub-article><body><p>Reviewer only text here.</p></body></sub-article>
    </article></pmc-articleset>
    """
    route = fulltext.PubMedCentralFullText(
        tmp_path, lookup(tmp_path), read_url=SavedPage(review_only), pause_seconds=0
    )

    assert route.fetch(PAPER) is None


def test_the_arxiv_page_hands_back_its_own_headings():
    # The heading is data and not a guess, which is what lets a quote record
    # the section it came from without asking a model. (10 December)
    sections = fulltext.read_paper(PAGE)

    assert [section.heading for section in sections] == [
        # The abstract sits above the first heading on an arXiv page.
        None,
        "1 Introduction",
        "5 Conclusion",
    ]
    assert sections[2].text.startswith("Future work should test")
    # The reference list carries a heading of its own, and it is not the paper.
    assert "References" not in [section.heading for section in sections]


def test_the_pubmed_central_copy_hands_back_its_own_headings():
    sections = fulltext.read_jats(JATS)

    assert [section.heading for section in sections] == [
        "Abstract",
        "Introduction",
        "Conclusion",
    ]
    # The heading is not repeated at the front of the words under it.
    assert sections[1].text.startswith("Yield loss")


def test_a_pdf_hands_back_one_part_with_no_heading(tmp_path):
    # A PDF holds placed glyphs and not sections, so a quote from one records
    # no section at all.
    route = fulltext.PdfFullText(
        tmp_path,
        fulltext.arxiv_pdf,
        fulltext.ARXIV_PDF_ROUTE,
        read_bytes=SavedFile(minimal_pdf(PDF_LINES)),
        pause_seconds=0,
    )

    result = route.fetch(PAPER)

    assert [section.heading for section in result.sections] == [None]


def test_the_whole_paper_is_the_sections_joined():
    # One definition of the paper, so the string the model reads and the
    # string the quote check searches hold the same words.
    sections = fulltext.read_paper(PAGE)
    result = FullTextResult(sections=sections, route="test", source_url="https://x")

    assert quotes.to_one_spelling(result.text) == quotes.join_sections(result.heading_and_words)[0]


def test_a_heading_the_page_never_closed_does_not_eat_the_paper():
    # html.parser closes nothing for you, and a page with an unclosed heading
    # exists. Reading the rest of the paper as part of that heading would
    # leave a run paying for a model call on the abstract alone.
    sections = fulltext.read_paper(
        "<article><p>Abstract words.</p>"
        "<h2>1 Introduction<p>Yield loss is large.</p>"
        "<h2>5 Conclusion</h2><p>Future work is needed.</p></article>"
    )

    assert [section.heading for section in sections] == [
        None,
        "1 Introduction",
        "5 Conclusion",
    ]
    assert sections[2].text == "Future work is needed."


def test_a_numbered_pubmed_section_does_not_repeat_its_heading():
    # A numbered section carries a <label> before its <title>, so the heading
    # is not at the front of the words and cannot be taken off the front.
    sections = fulltext.read_jats(
        "<article><front><article-meta><abstract><p>Abstract words.</p>"
        "</abstract></article-meta></front><body>"
        "<sec><label>3</label><title>Methods</title>"
        "<p>We measured by hand.</p></sec></body></article>"
    )

    assert sections[1].heading == "Methods"
    assert sections[1].text == "We measured by hand."
