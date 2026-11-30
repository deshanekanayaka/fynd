"""The list of outside services Fynd uses, and the shapes it passes around.

Fynd needs five things it does not own: a paper search service, a way to read a
paper's full text, a search for software that already exists, the AI models, and
the place the finished web pages are put. This file describes what each of those
five must be able to do, without saying how. A real one calls the internet and a
fake one, in stubs.py, does not, and the rest of Fynd cannot tell them apart.

It also holds the small record types that get passed in and out, such as Paper
and Solution. Those exist so that a service's own reply format never spreads
through the program. When a service changes its format, only its own file
changes.
"""

import dataclasses
import decimal
import pathlib
from typing import Protocol

import psycopg


@dataclasses.dataclass(frozen=True)
class Paper:
    """One paper a search service found."""

    source_id: str
    title: str
    authors: tuple[str, ...]
    year: int
    url: str


@dataclasses.dataclass(frozen=True)
class Gap:
    """One sentence where a paper says what is still missing."""

    sentence: str
    paper_section: str | None


@dataclasses.dataclass(frozen=True)
class Solution:
    """Something that already exists and does part of the job."""

    name: str
    url: str
    kind: str


@dataclasses.dataclass(frozen=True)
class ProposalDraft:
    """A written proposal that nothing has scored yet."""

    title: str
    problem: str
    how_it_differs: str
    getting_started: str
    research_domain: str


@dataclasses.dataclass(frozen=True)
class ModelCost:
    """What one paid call cost, which is one model_calls row.

    The adapter has no database, so it reports its cost and the pipeline writes
    the row. One owner per table.
    """

    model: str
    tokens_in: int
    tokens_out: int
    cost_gbp: decimal.Decimal
    duration_ms: int


@dataclasses.dataclass(frozen=True)
class CitedQuote:
    """One quote on a published page, beside the paper it came from.

    The plain summary is a plain string and never an empty box. That is the
    guard in the type: a site export holding an unsummarized quote cannot be
    built at all.
    """

    sentence: str
    plain_summary: str
    paper_title: str
    paper_url: str
    paper_year: int


@dataclasses.dataclass(frozen=True)
class PublishedProposal:
    """One proposal as the site shows it, with everything its page needs."""

    id: str
    title: str
    problem: str
    how_it_differs: str
    getting_started: str
    problem_domain: str
    research_domain: str
    quotes: tuple[CitedQuote, ...]
    solutions: tuple[Solution, ...]


@dataclasses.dataclass(frozen=True)
class SiteExport:
    """Everything the site shows, read out of the database."""

    proposals: tuple[PublishedProposal, ...]
    domains: tuple[str, ...]


# The five classes below are Protocols, which means each one is a description of
# what a thing must be able to do and not a thing that does it. The bodies are
# three dots because nobody ever calls these. The working versions live in
# stubs.py today and in the real adapter files later, and any class with
# matching methods counts as one.
class PaperSearch(Protocol):
    def search(self, query: str, since_year: int) -> list[Paper]:
        """Find papers for one search query, published in or after a year."""
        ...


class FullText(Protocol):
    def fetch(self, paper: Paper) -> str | None:
        """Read the full text of a paper, or None for a paywall or a dead link."""
        ...


class SolutionSearch(Protocol):
    def search(self, gap: Gap) -> list[Solution]:
        """Find what already exists for one gap."""
        ...


# One Models seam and not three, because one account, one key and one bill sit
# behind every paid call. Every method hands back the value the pipeline needs,
# already in a Fynd type, and the cost facts for the model_calls row.
class Models(Protocol):
    def find_gap_sentences(self, full_text: str) -> tuple[list[Gap], ModelCost]:
        """Pull the gap sentences out of one paper."""
        ...

    def write_proposal(
        self, gap: Gap, solutions: list[Solution]
    ) -> tuple[ProposalDraft, ModelCost]:
        """Write a proposal for one gap, knowing what already exists."""
        ...

    def plain_summary(self, sentence: str) -> tuple[str, ModelCost]:
        """Say one quoted sentence again in day-to-day words."""
        ...

    def judge(self, draft: ProposalDraft) -> tuple[decimal.Decimal, ModelCost]:
        """Score a written proposal out of ten."""
        ...


class Host(Protocol):
    def publish(self, site: SiteExport) -> list[pathlib.Path]:
        """Build the whole site and return the files written."""
        ...


@dataclasses.dataclass(frozen=True)
class Adapters:
    """Everything outside Fynd that one command touches.

    The connection rides in the bundle so that discover and publish keep the
    signature the ticket names. The caller owns the transaction: nothing inside
    either command commits.
    """

    connection: psycopg.Connection
    papers: PaperSearch
    full_text: FullText
    solutions: SolutionSearch
    models: Models
    host: Host


def live(connection: psycopg.Connection) -> Adapters:
    """Build the bundle that talks to the real services.

    Args:
        connection: The open database connection the pipeline writes through.

    Returns:
        The bundle of real adapters.

    Raises:
        NotImplementedError: Always, for now. Issues 6 to 12 fill in one
            adapter each, and this function is where each one is wired in.
    """
    raise NotImplementedError(
        "No real adapter exists yet. Use fynd.stubs.adapters to run the path "
        "with no outside service."
    )
