"""The words of a paper, read from the free copy that exists.

Route one of issue 6: arXiv's readable web version. Measured on 3 December,
one paper in five has no such version, and the later routes of that ticket
aim at those. This file is deliberately only the first route, so the number
it leaves unread is measured before more work is spent on it.

The text never reaches the database. It is handed to the run, and a copy sits
in a local folder that is thrown away and fetched again, which is what R4 of
docs/PRD.md allows for a paper whose licence does not let Fynd keep it.
"""

import html.parser
import pathlib
import time
import urllib.error
import urllib.request
from collections.abc import Callable

from fynd import cache
from fynd.adapters import FullTextResult, Paper

# Where arXiv keeps the readable version. The id carries no version number,
# so arXiv serves the newest one.
ARXIV_HTML = "https://arxiv.org/html/{source_id}"

ROUTE = "arxiv html"

USER_AGENT = "fynd/0.1 (https://github.com/deshanekanayaka/fynd)"

# How long a fetched paper is reused before it is read again. A paper changes
# far more rarely than a search answer does.
CACHE_DAYS = 30

# What to wait between calls, and how many times to try a server that is busy
# rather than missing.
PAUSE_SECONDS = 3
TRIES = 3

# The two answers that are a fact about the paper: arXiv has no readable
# version of it. Every other refusal, 403 and 401 among them, is a fact about
# the asker or the server, and must never settle a paper for ninety days.
MISSING = (404, 410)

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


class Reader(html.parser.HTMLParser):
    """Pulls the readable words out of one arXiv page.

    The page is LaTeXML output, which means the paper sits inside one
    <article> tag, each part is a <section>, and the mathematics is markup
    rather than words.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.found_article = False
        self.in_article = False
        # How deep inside something that is not the paper we are. Counted
        # rather than a flag, because these tags nest.
        self.skipping = 0
        self.depth = 0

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
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False
            return
        if not self.in_article or tag in VOID_TAGS:
            return
        if self.skipping and self.depth <= self.skipping:
            self.skipping = 0
        self.depth -= 1
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_article and not self.skipping:
            self.parts.append(data)

    def text(self) -> str:
        """The words of the paper, one blank line between parts."""
        lines = [" ".join(line.split()) for line in "".join(self.parts).split("\n")]
        return "\n".join(line for line in lines if line)


def read_paper(page: str) -> str | None:
    """Turn one arXiv page into the words of the paper.

    Args:
        page: The HTML arXiv served.

    Returns:
        The readable text, or None when the page holds no paper at all, which
        is what a holding page or an error page looks like.
    """
    reader = Reader()
    reader.feed(page)
    if not reader.found_article:
        return None
    text = reader.text()
    return text or None


def fetch_over_http(url: str) -> str:
    """Read one page.

    Args:
        url: The address to read.

    Returns:
        The body of the page, as text.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read().decode("utf-8", "replace")


class ArxivFullText:
    """Reads the body of a paper from arXiv's readable web version."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        fetch: Callable[[str], str] = fetch_over_http,
        pause_seconds: float = PAUSE_SECONDS,
        tries: int = TRIES,
    ):
        """
        Args:
            cache_dir: Where fetched papers sit. It is created if missing.
            fetch: What reads one URL. A test hands in its own, so the suite
                needs no network. It is kept as read_url, because fetch is
                the name of the seam's own method.
            pause_seconds: How long to wait between calls to arXiv.
            tries: How many times to ask a server that is busy.
        """
        self.cache_dir = cache_dir
        self.read_url = fetch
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
            for attempt in range(1, self.tries + 1):
                time.sleep(self.pause_seconds)
                try:
                    return self.read_url(url)
                except urllib.error.HTTPError as error:
                    if error.code in MISSING:
                        # The ordinary answer for a paper arXiv holds only as
                        # a PDF, so it is a result and not a fault. The empty
                        # body fails the check below, nothing is kept, and
                        # the caller is told None.
                        return ""
                    if attempt == self.tries:
                        raise
                except (urllib.error.URLError, TimeoutError):
                    # A timeout, a refused connection or a name that would
                    # not resolve. None of those is a fact about the paper,
                    # so they are tried again and then handed on.
                    # HTTPError is a URLError, so its branch sits first.
                    if attempt == self.tries:
                        raise
            return ""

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
        text = read_paper(page)
        if text is None:
            return None
        return FullTextResult(text=text, route=ROUTE, source_url=url)
