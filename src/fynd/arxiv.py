"""The real paper search, which asks arXiv.

One search of one seed query, which is one line of search words for a problem
domain. arXiv answers in Atom, which is XML, and asks for no key. An answer
that parses is kept on disk for a day, so running the same search again during
development costs nothing and asks arXiv nothing.

Every paper arXiv holds is free to read, so no second service is asked whether
a paper is open access. The later routes of issue 6 do ask, in fynd.fulltext,
because the free copy of a paper is not always the publisher's own page.
"""

import pathlib
import re
import time
import urllib.parse
from collections.abc import Callable
from xml.etree import ElementTree

from fynd import cache, web
from fynd.adapters import Paper

API = "https://export.arxiv.org/api/query"

# The Atom namespace every tag in the answer sits in.
ATOM = "{http://www.w3.org/2005/Atom}"

# arXiv's own namespace, which carries the one tag Atom has no room for: the
# category the paper's author chose at upload time. (14 December)
ARXIV = "{http://arxiv.org/schemas/atom}"

# How many papers one search asks for. A run stops at twenty papers it could
# read, and roughly one paper in five has no readable full text, so twenty five
# is the smallest page that can still fill a run.
PAGE_SIZE = 25

# How long a saved answer is served before arXiv is asked again. A day keeps a
# morning of development free, and still lets a scheduled run see what was
# published since yesterday.
CACHE_DAYS = 1


class ArxivPaperSearch:
    """Finds recent papers on arXiv, and remembers every answer on disk."""

    def __init__(
        self,
        cache_dir: pathlib.Path,
        read_url: Callable[[str], str] = web.read,
        page_size: int = PAGE_SIZE,
        pause_seconds: float = web.PAUSE_SECONDS,
    ):
        """
        Args:
            cache_dir: Where the answers are kept. It is created if it is
                missing.
            read_url: What reads one address. A test hands in its own, so the
                suite needs no network.
            page_size: How many papers one search asks for.
            pause_seconds: How long to wait before each call to arXiv.
        """
        self.cache_dir = cache_dir
        self.read_url = read_url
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

        def ask() -> str:
            # arXiv asks for a few seconds between calls, and a run makes one
            # call per seed query.
            time.sleep(self.pause_seconds)
            return self.read_url(url)

        # parse is the check: an error page is never kept, because it would
        # be served forever and every later run for this query would fail
        # with no way out but deleting the file by hand.
        return cache.answer(
            self.cache_dir,
            url,
            ask,
            check=parse,
            max_age_days=CACHE_DAYS,
            suffix=".xml",
        )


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
                category=category_of(entry),
                abstract=abstract_of(entry),
            )
        )
    return papers


def category_of(entry: ElementTree.Element) -> str | None:
    """Read the category the paper's own author gave it.

    Every paper arXiv holds carries one, and that was measured: the nine seed
    queries returned 225 papers on 14 December and not one was missing it. It
    still returns None rather than raising, because a feed that stopped
    carrying the tag is a fact about arXiv, and the paper is still worth
    reading. The proposal then lands on 'other', which the run counts.

    Args:
        entry: The entry to read.

    Returns:
        The category, for example "cs.CV", or None if the entry carries none.
    """
    found = entry.find(f"{ARXIV}primary_category")
    if found is None:
        return None
    return found.get("term")


def abstract_of(entry: ElementTree.Element) -> str | None:
    """Read the abstract arXiv sends, which is the Atom summary tag.

    The field screen of issue 66 reads it beside the title, so it is kept
    instead of being read and thrown away. It returns None rather than raising,
    for the reason category_of gives above: a feed that stopped carrying the
    tag is a fact about arXiv, and the paper is still worth something. The
    screen then asks about the title alone.

    Args:
        entry: The entry to read.

    Returns:
        The abstract on one line, or None if the entry carries none and None
        for a tag holding nothing but spaces. None and never an empty string,
        because the pipeline fills a missing abstract in on a later run and
        that backfill asks whether the column is null.
    """
    try:
        # One line, because the feed wraps it and the words are what a model
        # reads.
        return " ".join(text_of(entry, "summary").split()) or None
    except ValueError:
        return None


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
