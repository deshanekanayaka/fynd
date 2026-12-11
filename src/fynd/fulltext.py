"""The words of a paper, read from the free copy that exists.

Issue 6 has three routes and they are tried in order. arXiv's readable web
version comes first, because every paper in the catalog was found on arXiv
and the page carries real headings. Measured on 7 December, that route read
23 of 30 agriculture papers, and all seven failures were published before
2024, because the rendering is a recent arXiv feature.

The other two routes are how an older paper is read. Both start from one
question to OpenAlex, which answers with a PubMed Central id when the paper
sits there, and with the best free copy it knows of otherwise. PubMed Central
goes first of the two, because its XML carries headings and a PDF does not.

No model ever reads a document here. Parsing is free and a model is not.

The text never reaches the database. It is handed to the run, and a copy sits
in a local folder that is thrown away and fetched again, which is what R4 of
docs/PRD.md allows for a paper whose licence does not let Fynd keep it.
"""

import dataclasses
import html.parser
import io
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
from collections.abc import Callable
from functools import partial
from xml.etree import ElementTree

from pdfminer.high_level import extract_text
from pdfminer.pdfexceptions import PDFException

from fynd import cache, web
from fynd.adapters import FullText, FullTextResult, Paper, Section
from fynd.quotes import bare_letters, plain_words

# Where arXiv keeps the readable version. The id carries no version number,
# so arXiv serves the newest one.
ARXIV_HTML = "https://arxiv.org/html/{source_id}"

ROUTE = "arxiv html"

# Where arXiv keeps the PDF. Every paper arXiv holds has one, which is why
# this is the last route and the one that catches the rest.
ARXIV_PDF = "https://arxiv.org/pdf/{source_id}"

ARXIV_PDF_ROUTE = "arxiv pdf"

# Where OpenAlex answers questions about one paper. It needs no key, and it
# already sits in the search, which is why it was chosen over Unpaywall.
# (5 December, "Ask where a free copy lives, before dropping a paper")
OPENALEX = "https://api.openalex.org/works"

# Where PubMed Central serves the whole paper as XML. It needs no key, and it
# answers with an error for a paper it holds only as an abstract.
PMC_XML = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    "?db=pmc&retmode=xml&id={pmc_id}"
)

PMC_ROUTE = "pubmed central xml"
COPY_ROUTE = "repository pdf"

# What to wait before each call to a service that is not arXiv. OpenAlex and
# PubMed Central both allow several calls a second, so one second is already
# polite, and a run makes at most two of these calls per paper.
POLITE_PAUSE_SECONDS = 1

# How short a parsed PDF may be and still count as a paper. A scanned page is
# a picture of a paper, so it parses to a page number and nothing else, and a
# gap sentence lives in a discussion that is thousands of characters long.
LEAST_CHARACTERS = 500

# How long a fetched page is reused before it is read again. R4 of
# docs/PRD.md allows a temporary working copy and not a stored one, so this
# stays short enough to be temporary and long enough to save a week's work.
CACHE_DAYS = 7

# How many times to ask a server that is busy rather than missing.
TRIES = 3

# Tags that never close, so counting them in would leave the reader stuck
# inside a section it meant to skip, and silently drop the rest of the paper.
VOID_TAGS = frozenset(
    {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
     "meta", "param", "source", "track", "wbr"}
)

# Tags whose text is not the paper.
SKIPPED_TAGS = frozenset({"script", "style", "math", "nav", "head"})

# Classes whose whole section is not the paper. The reference list is the one
# that matters: a gap sentence found in it would quote another author's title.
SKIPPED_CLASSES = ("ltx_bibliography", "ltx_page_navbar", "ltx_page_footer")

# Tags that end a line, so sentences from two paragraphs never run together.
BLOCK_TAGS = frozenset(
    {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li"}
)

# The tags that name a part of the paper. What is inside one of these is the
# heading of everything that follows it, and not a sentence of the paper.
HEADING_TAGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})


class Reader(html.parser.HTMLParser):
    """Pulls the readable words out of one arXiv page.

    The page is LaTeXML output, which means the paper sits inside one
    <article> tag, each part is a <section>, and the mathematics is markup
    rather than words.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        # One entry per section as it is read, each holding the heading the
        # authors gave it and the pieces of text under it. The paper opens
        # with a part that has no heading yet, where the abstract sits.
        self.so_far: list[tuple[str | None, list[str]]] = [(None, [])]
        self.found_article = False
        self.in_article = False
        # The words of the heading being read right now, or None when we are
        # not inside one. A heading's own words do not belong in the body of
        # the section above it. Named apart from found_article, which is a
        # different question.
        self.heading_words: list[str] | None = None
        # How deep inside something that is not the paper we are. Counted
        # rather than a flag, because these tags nest.
        self.skipping = 0
        self.depth = 0

    def add(self, piece: str) -> None:
        """Put one piece of text in the section being read."""
        self.so_far[-1][1].append(piece)

    def close_heading(self) -> None:
        """End the heading being read, and open the section under it.

        Called by the closing tag, and also by the next block tag to open,
        because html.parser never closes a tag for you and a page with an
        unclosed heading does exist. Without the second caller every word
        after that heading would be read as part of it, and the paper would
        come back holding its abstract and nothing else.
        """
        if self.heading_words is None:
            return
        name = " ".join("".join(self.heading_words).split())
        self.heading_words = None
        # Everything from here on belongs under this heading.
        self.so_far.append((name or None, []))

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.found_article = True
            self.in_article = True
            self.depth = 0
            return
        if not self.in_article:
            return
        if tag in VOID_TAGS:
            return
        self.depth += 1
        classes = dict(attrs).get("class") or ""
        if tag in SKIPPED_TAGS or any(name in classes for name in SKIPPED_CLASSES):
            if self.skipping == 0:
                self.skipping = self.depth
        if tag in HEADING_TAGS and not self.skipping:
            self.heading_words = []
        elif tag in BLOCK_TAGS:
            # A block tag inside a heading means the page never closed it.
            self.close_heading()
        if tag in BLOCK_TAGS:
            self.add("\n")

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False
            return
        if not self.in_article or tag in VOID_TAGS:
            return
        if self.skipping and self.depth <= self.skipping:
            self.skipping = 0
        self.depth -= 1
        if tag in HEADING_TAGS:
            self.close_heading()
        if tag in BLOCK_TAGS:
            self.add("\n")

    def handle_data(self, data):
        if not self.in_article or self.skipping:
            return
        if self.heading_words is not None:
            self.heading_words.append(data)
            return
        self.add(data)

    def sections(self) -> tuple[Section, ...]:
        """The parts of the paper, in the order the page has them.

        Returns:
            One Section per heading the page carried, with the words under it
            tidied to one line per paragraph. A part that turned out to hold
            no words is left out, which is what a heading above a dropped
            figure leaves behind.
        """
        kept = []
        for heading, pieces in self.so_far:
            lines = [" ".join(line.split()) for line in "".join(pieces).split("\n")]
            text = "\n".join(line for line in lines if line)
            if text:
                kept.append(Section(heading=heading, text=text))
        return tuple(kept)


def read_paper(page: str) -> tuple[Section, ...] | None:
    """Turn one arXiv page into the parts of the paper.

    Args:
        page: The HTML arXiv served.

    Returns:
        The readable sections, or None when the page holds no paper at all,
        which is what a holding page or an error page looks like.
    """
    reader = Reader()
    reader.feed(page)
    if not reader.found_article:
        return None
    return reader.sections() or None


# A paper is a bigger page than a search answer, so it gets longer to arrive.
read_page = partial(web.read, timeout=60)
read_file = partial(web.read_bytes, timeout=60)


def read_patiently(
    read_once: Callable[[], str | bytes],
    pause_seconds: float,
    tries: int,
    missing: str | bytes,
):
    """Read one address, asking again while the server is only busy.

    Every route needs the same three rules, so they live here once: wait
    before each call, ask again when the server is busy, and tell a missing
    page apart from a server that would not answer.

    Args:
        read_once: What reads the address, with no arguments.
        pause_seconds: How long to wait before each call.
        tries: How many times to ask a server that is busy.
        missing: What to hand back when the server says there is no such
            page. It is the empty answer, which every caller then refuses.

    Returns:
        Whatever read_once returned, or `missing` for a page that is not
        there.

    Raises:
        urllib.error.URLError: If the last try failed for a reason that is not
            a missing page, such as a timeout, a refusal or a server that
            stayed busy. None of those is a fact about the paper.
    """
    for attempt in range(1, tries + 1):
        time.sleep(pause_seconds)
        try:
            return read_once()
        except urllib.error.HTTPError as error:
            if error.code in web.MISSING:
                # The ordinary answer for a paper this service does not hold,
                # so it is a result and not a fault. Asking again is waste.
                return missing
            if attempt == tries:
                raise
        except (urllib.error.URLError, TimeoutError):
            # A timeout, a refused connection or a name that would not
            # resolve. None of those is a fact about the paper, so they are
            # tried again and then handed on. HTTPError is a URLError, so its
            # branch sits first.
            if attempt == tries:
                raise
    return missing


class ArxivFullText:
    """Reads the body of a paper from arXiv's readable web version."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        read_url: Callable[[str], str] = read_page,
        pause_seconds: float = web.PAUSE_SECONDS,
        tries: int = TRIES,
    ):
        """
        Args:
            cache_dir: Where fetched pages sit. It is created if missing.
            read_url: What reads one address. A test hands in its own, so the
                suite needs no network.
            pause_seconds: How long to wait between calls to arXiv.
            tries: How many times to ask a server that is busy.
        """
        self.cache_dir = cache_dir
        self.read_url = read_url
        self.pause_seconds = pause_seconds
        self.tries = tries

    def fetch(self, paper: Paper) -> FullTextResult | None:
        """Read the words of one paper.

        Args:
            paper: The paper to read.

        Returns:
            The text with the route that produced it, or None when arXiv has
            no readable version of this paper.

        Raises:
            urllib.error.URLError: If every try failed for a reason that is
                not a missing paper, such as a timeout, a refusal or a server
                that stayed busy. None of those is a fact about the paper, so
                the caller must be able to tell them from None, and leave the
                paper to a later run.
        """
        url = ARXIV_HTML.format(source_id=paper.source_id)

        def ask() -> str:
            # An empty body fails the check below, so nothing is kept and the
            # caller is told None.
            return read_patiently(
                lambda: self.read_url(url), self.pause_seconds, self.tries, ""
            )

        def keep_only_a_paper(page: str) -> None:
            if read_paper(page) is None:
                raise ValueError("The page holds no paper.")

        try:
            page = cache.answer(
                self.cache_dir,
                url,
                ask,
                check=keep_only_a_paper,
                max_age_days=CACHE_DAYS,
                suffix=".html",
            )
        except ValueError:
            # No readable version, a holding page, or an error page. Nothing
            # was kept, so a later run asks again.
            return None
        sections = read_paper(page)
        if sections is None:
            return None
        return FullTextResult(sections=sections, route=ROUTE, source_url=url)


@dataclasses.dataclass(frozen=True)
class FreeCopy:
    """Where the free copies of one paper live, as OpenAlex sees it."""

    pmc_id: str | None
    pdf_url: str | None


class OpenAlexLookup:
    """Asks OpenAlex where the free copies of a paper are.

    One question serves both of the later routes, so the answer is asked for
    once and kept on disk. OpenAlex is asked by title, because a paper found
    on arXiv carries an arXiv id and OpenAlex is not asked by that.
    """

    def __init__(
        self,
        cache_dir: pathlib.Path,
        read_url: Callable[[str], str] = web.read,
        pause_seconds: float = POLITE_PAUSE_SECONDS,
        tries: int = TRIES,
    ):
        """
        Args:
            cache_dir: Where the answers sit. It is created if missing.
            read_url: What reads one address. A test hands in its own, so the
                suite needs no network.
            pause_seconds: How long to wait before each call to OpenAlex.
            tries: How many times to ask a server that is busy.
        """
        self.cache_dir = cache_dir
        self.read_url = read_url
        self.pause_seconds = pause_seconds
        self.tries = tries

    def about(self, paper: Paper) -> FreeCopy | None:
        """Ask where the free copies of one paper live.

        Args:
            paper: The paper to ask about.

        Returns:
            What OpenAlex knows, or None when it holds no paper of this title.
            A work whose title is not this title is also None, because a title
            search answers with the closest paper it has, and reading another
            author's paper as this one would quote the wrong words.

        Raises:
            urllib.error.URLError: If OpenAlex could not be reached.
        """
        words = plain_words(paper.title)
        if not words:
            # A title written in another script leaves no words to search for,
            # and then every answer would match it, including the wrong paper.
            return None
        # The words of the title and not the title itself: a comma in a
        # title would end the filter, and a colon would start a new one.
        url = OPENALEX + "?" + urllib.parse.urlencode(
            {"filter": f"title.search:{' '.join(words)}", "per-page": 1}
        )

        def ask() -> str:
            return read_patiently(
                lambda: self.read_url(url), self.pause_seconds, self.tries, ""
            )

        try:
            answer = cache.answer(
                self.cache_dir,
                url,
                ask,
                check=works,
                max_age_days=CACHE_DAYS,
                suffix=".json",
            )
            # Read inside the same try, because a saved answer is checked when
            # it is written and not when it is read. A file that was cut short
            # by a full disk would otherwise raise here and kill the run.
            found = works(answer)
        except ValueError:
            # Not an OpenAlex answer at all. Nothing was kept, so a later run
            # asks again, and this paper is one the next route tries.
            return None
        if not found:
            return None
        work = found[0]
        if bare_letters(work.get("title") or "") != bare_letters(paper.title):
            return None
        # OpenAlex writes the id as an address, and PubMed Central wants the
        # id out of it.
        pmc = re.search(r"PMC\d+", (work.get("ids") or {}).get("pmcid") or "")
        return FreeCopy(pmc_id=pmc.group() if pmc else None, pdf_url=pdf_url(work))


def works(answer: str) -> list[dict]:
    """Read the works out of one OpenAlex answer.

    Args:
        answer: The JSON OpenAlex sent.

    Returns:
        The works it found, which is empty when it holds no such paper.

    Raises:
        ValueError: If the answer is not an OpenAlex answer, which is what a
            down service or a changed address looks like. An answer that
            raises is never kept.
    """
    try:
        body = json.loads(answer)
    except json.JSONDecodeError as error:
        raise ValueError(f"The answer is not from OpenAlex: {error}") from error
    found = body.get("results") if isinstance(body, dict) else None
    if not isinstance(found, list):
        raise ValueError("The answer from OpenAlex holds no list of works.")
    return found


def pdf_url(work: dict) -> str | None:
    """Find a PDF among the copies OpenAlex lists for one paper.

    Args:
        work: One work out of an OpenAlex answer.

    Returns:
        The address of a free PDF, or None when every copy it lists is a web
        page. Measured on 8 December: the best copy of a paper often has a
        landing page and no PDF, so every copy is looked at and not only that
        one. A landing page is not followed, because the parser reads a
        document and a page of links is not one. A copy that is not free is
        not followed either: Fynd has no licence to keep it, and the fetch
        would land on a sign-in page anyway.
    """
    best = work.get("best_oa_location") or {}
    # The best copy is a free one by definition. Every other copy says so
    # itself, and the ones that do not are the publisher's paywalled page.
    others = [
        copy
        for copy in work.get("locations") or []
        if isinstance(copy, dict) and copy.get("is_oa")
    ]
    for copy in [best, *others]:
        if isinstance(copy, dict) and copy.get("pdf_url"):
            return copy["pdf_url"]
    return None


# Tags whose words are not the paper. The reference list is the one that
# matters, and xref is the "[4]" a citation leaves in the middle of a
# sentence, which is noise in a quoted sentence.
SKIPPED_JATS = frozenset(
    {"ref-list", "table-wrap", "fig", "xref", "graphic", "label",
     "disp-formula", "inline-formula", "tex-math"}
)

# Tags that end a line, so a heading and the paragraph under it stay apart.
BLOCK_JATS = frozenset({"p", "title", "sec", "abstract", "caption"})


def jats_words(element: ElementTree.Element) -> str:
    """Collect the words inside one tag of a PubMed Central paper.

    Args:
        element: The tag to read, with everything inside it.

    Returns:
        The words, with a line break after each part. The text that follows a
        dropped tag is kept, because a sentence carries on after a citation.
    """
    if element.tag in SKIPPED_JATS:
        return ""
    parts = [element.text or ""]
    for child in element:
        parts.append(jats_words(child))
        parts.append(child.tail or "")
    if element.tag in BLOCK_JATS:
        parts.append("\n")
    return "".join(parts)


def tidy(words: str) -> str:
    """One line per paragraph, with the empty lines gone.

    Args:
        words: Text with line breaks wherever a block tag ended.

    Returns:
        The same words, one line per paragraph.
    """
    lines = [" ".join(line.split()) for line in words.split("\n")]
    return "\n".join(line for line in lines if line)


def read_jats(document: str) -> tuple[Section, ...] | None:
    """Turn one PubMed Central answer into the parts of the paper.

    Args:
        document: The XML PubMed Central sent.

    Returns:
        The readable sections, or None when the answer holds no paper. That is
        what an error answer looks like, and also what a paper PubMed Central
        holds only as an abstract looks like.
    """
    try:
        root = ElementTree.fromstring(document)
    except ElementTree.ParseError:
        return None
    # The answer wraps the paper in a set, even when it holds one paper.
    article = root if root.tag == "article" else root.find("article")
    if article is None:
        return None
    # The paper's own front matter and its own body, and nothing deeper. A
    # record carries the reviewers' reports and the authors' replies to them
    # as sub-articles, and each of those has an abstract and a body of its
    # own. Reading the whole tree would quote a reviewer as the author.
    body = article.find("./body")
    if body is None:
        return None
    sections = []
    # The paper's own title, which is the first thing a reader of the PDF or
    # of the arXiv page sees, and the one part of a paper that says which
    # paper it is. Check 3 of issue 8 looks for the recorded title in these
    # words, so a route that leaves the title out refuses every paper it
    # reads. No heading, because a title is not a section.
    title = article.find("./front/article-meta/title-group/article-title")
    if title is not None:
        words = tidy(jats_words(title))
        if words:
            sections.append(Section(heading=None, text=words))
    # Route one keeps the abstract, so this route keeps it too.
    for abstract in article.findall("./front/article-meta/abstract"):
        words = tidy(jats_words(abstract))
        if words:
            sections.append(Section(heading="Abstract", text=words))
    # One section per part of the body. A <sec> carries its own <title>, which
    # is the heading, and jats_words puts that title at the front of the words
    # it returns, so the heading is taken off the front again.
    for part in body:
        heading = None
        title = part.find("title") if part.tag == "sec" else None
        if title is not None:
            heading = tidy(jats_words(title)) or None
            # Taken out of the tree rather than off the front of the words,
            # because a numbered section carries a <label> before its <title>
            # and the heading is then not at the front at all. The tree is
            # this function's own copy and nothing reads it again.
            part.remove(title)
        words = tidy(jats_words(part))
        if words:
            sections.append(Section(heading=heading, text=words))
    return tuple(sections) or None


class PubMedCentralFullText:
    """Reads the body of a paper from the XML PubMed Central serves."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        lookup: OpenAlexLookup,
        read_url: Callable[[str], str] = read_page,
        pause_seconds: float = POLITE_PAUSE_SECONDS,
        tries: int = TRIES,
    ):
        """
        Args:
            cache_dir: Where fetched documents sit. It is created if missing.
            lookup: What says whether PubMed Central holds this paper.
            read_url: What reads one address. A test hands in its own.
            pause_seconds: How long to wait before each call.
            tries: How many times to ask a server that is busy.
        """
        self.cache_dir = cache_dir
        self.lookup = lookup
        self.read_url = read_url
        self.pause_seconds = pause_seconds
        self.tries = tries

    def fetch(self, paper: Paper) -> FullTextResult | None:
        """Read the words of one paper from PubMed Central.

        Args:
            paper: The paper to read.

        Returns:
            The text with the route that produced it, or None when PubMed
            Central has no readable copy of this paper.

        Raises:
            urllib.error.URLError: If a service could not be reached. The
                caller must tell that from None and leave the paper to a
                later run.
        """
        copy = self.lookup.about(paper)
        if copy is None or copy.pmc_id is None:
            # Nothing to ask for, so PubMed Central is never called.
            return None
        url = PMC_XML.format(pmc_id=copy.pmc_id)

        def ask() -> str:
            return read_patiently(
                lambda: self.read_url(url), self.pause_seconds, self.tries, ""
            )

        def keep_only_a_paper(document: str) -> None:
            if read_jats(document) is None:
                raise ValueError("The answer holds no paper.")

        try:
            document = cache.answer(
                self.cache_dir,
                url,
                ask,
                check=keep_only_a_paper,
                max_age_days=CACHE_DAYS,
                suffix=".xml",
            )
        except ValueError:
            return None
        sections = read_jats(document)
        if sections is None:
            return None
        return FullTextResult(sections=sections, route=PMC_ROUTE, source_url=url)


def read_pdf(document: bytes) -> str | None:
    """Turn one PDF into the words of the paper.

    Args:
        document: The bytes the server sent.

    Returns:
        The readable text, or None when the bytes are not a PDF or hold too
        few words to be a paper.
    """
    try:
        text = extract_text(io.BytesIO(document))
    except PDFException:
        # A sign-in page or an error page under an address ending in .pdf.
        return None
    lines = [" ".join(line.split()) for line in text.splitlines()]
    words = "\n".join(line for line in lines if line)
    return words if len(words) >= LEAST_CHARACTERS else None


def free_copy(lookup: OpenAlexLookup) -> Callable[[Paper], str | None]:
    """Build the finder that asks OpenAlex where the free copy of a paper is.

    Args:
        lookup: The OpenAlex lookup to ask.

    Returns:
        Something that takes a paper and hands back the address of a free PDF
        of it, or None. That copy is usually the accepted manuscript in a
        university repository, which is where most open copies of a paywalled
        paper live.
    """

    def address(paper: Paper) -> str | None:
        copy = lookup.about(paper)
        return copy.pdf_url if copy is not None else None

    return address


def arxiv_pdf(paper: Paper) -> str:
    """Say where arXiv keeps the PDF of a paper.

    Args:
        paper: The paper to read.

    Returns:
        The address of the PDF. arXiv has one for every paper it holds, so
        this route needs no service to tell it whether a copy exists.
    """
    return ARXIV_PDF.format(source_id=paper.source_id)


class PdfFullText:
    """Reads the body of a paper out of a PDF, with no model anywhere."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        find_url: Callable[[Paper], str | None],
        route: str,
        read_bytes: Callable[[str], bytes] = read_file,
        pause_seconds: float = POLITE_PAUSE_SECONDS,
        tries: int = TRIES,
    ):
        """
        Args:
            cache_dir: Where the words of fetched papers sit. It is created if
                missing.
            find_url: What says where the PDF of a paper is, or None when
                there is none.
            route: What this route is called on the paper's row.
            read_bytes: What reads one address as bytes. A test hands in its
                own, so the suite needs no network.
            pause_seconds: How long to wait before each call.
            tries: How many times to ask a server that is busy.
        """
        self.cache_dir = cache_dir
        self.find_url = find_url
        self.route = route
        self.read_bytes = read_bytes
        self.pause_seconds = pause_seconds
        self.tries = tries

    def fetch(self, paper: Paper) -> FullTextResult | None:
        """Read the words of one paper out of a PDF of it.

        Args:
            paper: The paper to read.

        Returns:
            The text with the route that produced it, or None when there is no
            PDF, or what arrived is not a document a parser can read.

        Raises:
            urllib.error.URLError: If a service could not be reached.
        """
        url = self.find_url(paper)
        if url is None:
            return None

        def ask() -> str:
            # The words are kept and the document is not. A PDF is a large
            # file Fynd has no licence to store, and the words are what the
            # run reads, so the parsing happens once per paper and not once
            # per run.
            document = read_patiently(
                lambda: self.read_bytes(url), self.pause_seconds, self.tries, b""
            )
            return read_pdf(document) or ""

        def keep_only_a_paper(text: str) -> None:
            if not text:
                raise ValueError("The copy holds no paper.")

        try:
            text = cache.answer(
                self.cache_dir,
                url,
                ask,
                check=keep_only_a_paper,
                max_age_days=CACHE_DAYS,
                suffix=".txt",
            )
        except ValueError:
            return None
        # One part with no heading. A PDF holds placed glyphs and not
        # sections, so a quote from it records no section, which is the case
        # quotes.paper_section has allowed since 28 November.
        return FullTextResult(
            sections=(Section(heading=None, text=text),),
            route=self.route,
            source_url=url,
        )


class FirstRouteThatReads:
    """Tries each route in turn and hands back the first words it gets."""

    def __init__(self, routes: list[FullText]):
        """
        Args:
            routes: The routes to try, in the order they are tried. Each one
                is a full text seam in its own right, so a chain of one route
                and a single route behave the same way.
        """
        self.routes = routes

    def fetch(self, paper: Paper) -> FullTextResult | None:
        """Read the words of one paper, by whichever route can.

        Args:
            paper: The paper to read.

        Returns:
            The text with the route that produced it, or None when every
            route says the paper has no readable copy.

        Raises:
            urllib.error.URLError: If no route read the paper and at least one
                of them could not reach its service. Nothing was learned about
                the paper in that case, so the caller leaves its outcome alone
                and a later run starts it again. A route that could not be
                reached is only raised once every later route has been tried,
                because one service being down must not settle a paper that
                the next service holds.
        """
        unreachable = None
        for route in self.routes:
            try:
                read = route.fetch(paper)
            except (urllib.error.URLError, TimeoutError) as error:
                unreachable = error
                continue
            if read is not None:
                return read
        if unreachable is not None:
            raise unreachable
        return None


def every_route(cache_dir: pathlib.Path) -> FirstRouteThatReads:
    """Build the routes of issue 6, in the order they are tried.

    The first two routes are the readable ones. arXiv's HTML and PubMed
    Central's XML carry real headings, so a quote can record the section it
    sat in, and a PDF carries the words in reading order and nothing else.

    Of the two PDF routes, arXiv's own copy goes first, because it is
    certainly this paper. The copy a repository holds is only probably this
    paper: measured on 8 December, one of the first three was the authors'
    reply to the reviewers, and that file carries the title of the paper
    inside it, so no title check catches it. So the copy that is sure of
    itself is read first, and the other one is what is left for a paper that
    was never on arXiv.

    Args:
        cache_dir: The folder the working copies sit in. Each route gets its
            own folder inside it, so the answers of one service are never
            mistaken for the answers of another.

    Returns:
        The full text adapter the pipeline uses.
    """
    lookup = OpenAlexLookup(cache_dir / "openalex")
    return FirstRouteThatReads(
        [
            ArxivFullText(cache_dir / "arxiv"),
            PubMedCentralFullText(cache_dir / "pubmed-central", lookup),
            PdfFullText(
                cache_dir / "arxiv-pdf",
                arxiv_pdf,
                ARXIV_PDF_ROUTE,
                # arXiv asks for a few seconds between calls.
                pause_seconds=web.PAUSE_SECONDS,
            ),
            PdfFullText(cache_dir / "free-copies", free_copy(lookup), COPY_ROUTE),
        ]
    )
