"""The real paper search, which asks arXiv.

One search of one seed query, which is one line of search words for a problem
domain. arXiv answers in Atom, which is XML, and asks for no key. An answer
that parses is kept on disk for a day, so running the same search again during
development costs nothing and asks arXiv nothing.

Every paper arXiv holds is free to read, so no second service is asked whether
a paper is open access. Issue 6 adds the first source where that is not true,
and the check belongs with it.
"""

import hashlib
import pathlib
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable

from fynd.adapters import Paper

API = "https://export.arxiv.org/api/query"

# The Atom namespace every tag in the answer sits in.
ATOM = "{http://www.w3.org/2005/Atom}"

# How many papers one search asks for. A run stops at twenty papers it could
# read, and roughly one paper in five has no readable full text, so twenty five
# is the smallest page that can still fill a run.
PAGE_SIZE = 25

# arXiv asks for a descriptive agent and a way to reach the person behind it.
USER_AGENT = "fynd/0.1 (https://github.com/deshanekanayaka/fynd)"

# How long a saved answer is served before arXiv is asked again. A day keeps a
# morning of development free, and still lets a scheduled run see what was
# published since yesterday.
CACHE_DAYS = 1

# What arXiv asks for between calls.
PAUSE_SECONDS = 3


def fetch_over_http(url: str) -> str:
    """Read one arXiv answer.

    Args:
        url: The query URL to read.

    Returns:
        The body of the answer, as text.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return answer.read().decode("utf-8")


class ArxivPaperSearch:
    """Finds recent papers on arXiv, and remembers every answer on disk."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        fetch: Callable[[str], str] = fetch_over_http,
        page_size: int = PAGE_SIZE,
        pause_seconds: float = PAUSE_SECONDS,
    ):
        """
        Args:
            cache_dir: Where the answers are kept. It is created if it is
                missing.
            fetch: What reads one URL. A test hands in its own, so the suite
                needs no network.
            page_size: How many papers one search asks for.
            pause_seconds: How long to wait before each call to arXiv.
        """
        self.cache_dir = cache_dir
        self.fetch = fetch
        self.page_size = page_size
        self.pause_seconds = pause_seconds

    def search(self, query: str, since_year: int) -> list[Paper]:
        """Find papers for one search query, published in or after a year.

        Args:
            query: The seed query to search for, for example "crop disease".
            since_year: The earliest year a paper may carry.

        Returns:
            The papers, the closest match first.

        Raises:
            ValueError: If the answer is not an arXiv feed, which is what a
                down service or a changed address looks like.
        """
        papers = parse(self._answer(self._url(query, since_year)))
        # The window rides in the query, and the year is checked again here,
        # because a wrong window would quietly fill the catalog with papers a
        # student cannot build on.
        return [paper for paper in papers if paper.year >= since_year]

    def _url(self, query: str, since_year: int) -> str:
        """Build the query URL for one search."""
        # The date range is part of the search words, which is how the arXiv
        # API takes it. The far end is a year nobody will reach.
        window = f"[{since_year}01010000 TO 299901010000]"
        return API + "?" + urllib.parse.urlencode(
            {
                "search_query": f"all:{query} AND submittedDate:{window}",
                "start": 0,
                "max_results": self.page_size,
                # Relevance, not date. Measured on 6 December: a date sort
                # over a loose match returns whatever was posted yesterday,
                # and an exact phrase of more than two words returns almost
                # nothing. Keyword relevance is the baseline that issue 32
                # scores and issue 33 improves.
                "sortBy": "relevance",
                "sortOrder": "descending",
            }
        )

    def _answer(self, url: str) -> str:
        """Read one answer, from disk if it was read recently."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        # The name is a hash of the URL, because a query holds spaces, slashes
        # and colons, and none of those belong in a file name.
        saved = self.cache_dir / f"{hashlib.sha256(url.encode()).hexdigest()}.xml"
        if saved.exists():
            age = time.time() - saved.stat().st_mtime
            if age < CACHE_DAYS * 24 * 60 * 60:
                return saved.read_text()
        # arXiv asks for a few seconds between calls, and a run makes one call
        # per seed query.
        time.sleep(self.pause_seconds)
        body = self.fetch(url)
        # Parsed before it is kept. An error page saved under this name would
        # be served forever, and every later run for this query would fail
        # with no way out but deleting the file by hand.
        parse(body)
        saved.write_text(body)
        return body


def parse(body: str) -> list[Paper]:
    """Turn one arXiv answer into papers.

    Args:
        body: The Atom feed arXiv sent.

    Returns:
        One Paper for each entry in the feed.

    Raises:
        ValueError: If the body is not an arXiv feed.
    """
    try:
        feed = ElementTree.fromstring(body)
    except ElementTree.ParseError as error:
        raise ValueError(f"The answer is not an arXiv feed: {error}") from error
    if feed.tag != f"{ATOM}feed":
        raise ValueError(f"The answer is not an arXiv feed, but a {feed.tag}.")

    papers = []
    for entry in feed.findall(f"{ATOM}entry"):
        # The id arXiv gives is a link, and its last part is the paper's own
        # id with its version, for example 2610.04456v1. The version is cut
        # off, because v1 and v2 are the same paper, and keeping it would let
        # the same paper enter the catalog twice and be paid for twice.
        versioned = text_of(entry, "id").rstrip("/").rsplit("/", 1)[-1]
        source_id = re.sub(r"v\d+$", "", versioned)
        papers.append(
            Paper(
                source_id=source_id,
                title=" ".join(text_of(entry, "title").split()),
                authors=tuple(
                    " ".join(name.text.split())
                    for author in entry.findall(f"{ATOM}author")
                    for name in author.findall(f"{ATOM}name")
                    if name.text
                ),
                year=int(text_of(entry, "published")[:4]),
                url=f"https://arxiv.org/abs/{source_id}",
            )
        )
    return papers


def text_of(entry: ElementTree.Element, tag: str) -> str:
    """Read one tag of one entry.

    Args:
        entry: The entry to read.
        tag: The tag name, without its namespace.

    Returns:
        The text of the tag.

    Raises:
        ValueError: If the entry has no such tag, which means the feed changed
            shape and the rest of the row would be wrong.
    """
    found = entry.find(f"{ATOM}{tag}")
    if found is None or found.text is None:
        raise ValueError(f"An arXiv entry has no {tag}.")
    return found.text
