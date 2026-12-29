"""What Fynd asks of the six services it does not own, and the records they
pass back. The working versions are in stubs.py.
"""

import dataclasses
import decimal
import pathlib
from typing import Protocol

import psycopg


@dataclasses.dataclass(frozen=True)
class Paper:
    """One paper a search service found.

    The category is the label the paper's own author gave it, for example
    "cs.CV". It rides with the paper because fynd.domains turns it into the
    proposal's research domain, so that name is a fact the code read rather
    than a claim a model made. It is empty for a source that publishes no
    taxonomy of its own. (14 December)

    The abstract is the paper's own summary. The field screen of issue 66 reads
    it beside the title, which is why it is kept now instead of being read and
    thrown away. It is empty for a paper stored before migration 009 and for a
    source that sends none, and the screen then asks about the title alone.
    (27 December)
    """

    source_id: str
    title: str
    authors: tuple[str, ...]
    year: int
    url: str
    category: str | None = None
    abstract: str | None = None


@dataclasses.dataclass(frozen=True)
class Section:
    """One part of a paper, under the heading its authors gave it.

    The heading is empty where the source carries none, which is every PDF,
    because a PDF holds placed glyphs and not sections.
    """

    heading: str | None
    text: str


@dataclasses.dataclass(frozen=True)
class FullTextResult:
    """The words of one paper, and where they came from.

    The route rides with the text because the pipeline stores it on the paper
    row, and the fetch rate per route is the number issue 6 is measured by.
    The text itself never reaches the database.

    The sections are the record and the whole text is worked out from them.
    Holding both would let a route fill one and leave the other empty, and
    that failure is silent: the gap step would read nothing and the paper
    would still be recorded as read.
    """

    sections: tuple[Section, ...]
    route: str
    source_url: str

    @property
    def text(self) -> str:
        """The whole paper as one string, with each heading above its part."""
        return "\n\n".join(
            f"{section.heading}\n{section.text}" if section.heading else section.text
            for section in self.sections
        )

    @property
    def heading_and_words(self) -> tuple[tuple[str | None, str], ...]:
        """Each section as a plain pair, which is what fynd.quotes takes."""
        return tuple((section.heading, section.text) for section in self.sections)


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
    """A written proposal that nothing has scored yet.

    No research domain. The writer used to name one, and since 14 December the
    pipeline reads it off the paper's own arXiv category instead, so a model
    cannot put a name on a filter button.
    """

    title: str
    problem: str
    how_it_differs: str
    getting_started: str


@dataclasses.dataclass(frozen=True)
class JudgeVerdict:
    """What the judge said about one written proposal.

    The score and the reason ride together because a rejection with no reason
    cannot be learned from, and nothing may store one without the other.

    There is no verdict with an empty score. A judge that answered with no
    number at all is the absence of a verdict, which the pipeline carries as
    None, and that proposal stays queued with its score box empty.
    (21 December)
    """

    score: decimal.Decimal
    reason: str


@dataclasses.dataclass(frozen=True)
class FieldVerdict:
    """Whether one paper is about one field, and why.

    The answer and the reason ride together because an answer with no reason is
    not evidence. Nothing may store one without the other, which is why the
    reason column of paper_field_relevance is required. (27 December)
    """

    is_about: bool
    reason: str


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
    """One proposal as the site shows it, with everything its page needs.

    The date it went live rides with it as a string, because the field page
    lists the newest idea first and a JSON file carries no date type. The
    pages sort on this value rather than trusting the order of the list.
    """

    id: str
    published_at: str
    title: str
    problem: str
    how_it_differs: str
    getting_started: str
    problem_domain: str
    research_domain: str
    quotes: tuple[CitedQuote, ...]
    solutions: tuple[Solution, ...]
    # The paper's own arXiv category and arXiv's own words for it, which the
    # page prints under the shelf. The code is None for a paper from a source
    # that publishes no taxonomy, and the name is None whenever fynd.domains
    # holds no row for the code, because arXiv owns those words and a guess
    # is the defect this pair exists to stop. (25 December)
    arxiv_category: str | None = None
    arxiv_category_name: str | None = None


@dataclasses.dataclass(frozen=True)
class SiteExport:
    """Everything the site shows, read out of the database."""

    proposals: tuple[PublishedProposal, ...]
    domains: tuple[str, ...]


# The six classes below are Protocols, which means each one is a description of
# what a thing must be able to do and not a thing that does it. The bodies are
# three dots because nobody ever calls these. The working versions live in
# stubs.py today and in the real adapter files later, and any class with
# matching methods counts as one.
class PaperSearch(Protocol):
    def search(self, query: str, since_year: int) -> list[Paper]:
        """Find papers for one search query, published in or after a year."""
        ...


class FullText(Protocol):
    def fetch(self, paper: Paper) -> "FullTextResult | None":
        """Read the words of a paper, or None when no free copy can be read."""
        ...


class SolutionSearch(Protocol):
    def search(self, gap: Gap) -> list[Solution]:
        """Find what already exists for one gap."""
        ...


# One Models seam and not three. Every method hands back the value the pipeline
# needs, already in a Fynd type, and the cost facts for the model_calls row,
# which is the same shape of answer whichever model or provider served it.
class Models(Protocol):
    # The name of the prompt this adapter asks for gap sentences with. It is
    # stored on every quote, and it belongs to whoever owns the prompt.
    gap_prompt_version: str

    # The name of the prompt the field screen asks with. It is stored on every
    # relevance answer, so two wordings stay comparable with one query.
    field_prompt_version: str

    def is_about_field(
        self, paper: Paper, field: str, meaning: str
    ) -> tuple["FieldVerdict", ModelCost]:
        """Say whether one paper is about one field, and why.

        The field's sentence goes in beside its name, because "energy" is
        Fynd's word and not the authors', and the word alone would be answered
        by a paper about the energy of a signal. (27 December)

        Args:
            paper: The paper, which carries the title and the abstract this
                reads. Nothing else about it is sent.
            field: The problem domain the run is searching in.
            meaning: The one sentence saying what that field means.
        """
        ...

    def find_gap_sentences(self, paper: str) -> tuple[list[str], ModelCost]:
        """Pull the gap sentences out of one paper.

        Sentences and not Gaps, because the model is asked for the words only.
        The section is worked out from where the sentence was found, so it is
        a fact the code knows rather than a claim a model made. (10 December)
        """
        ...

    def write_proposal(
        self, gap: Gap, solutions: list[Solution]
    ) -> tuple[ProposalDraft, ModelCost]:
        """Write a proposal for one gap, knowing what already exists."""
        ...

    def plain_summary(self, sentence: str) -> tuple[str, ModelCost]:
        """Say one quoted sentence again in day-to-day words."""
        ...

    def judge(
        self, draft: ProposalDraft, gap: Gap, paper: Paper
    ) -> tuple[JudgeVerdict, ModelCost]:
        """Score a written proposal out of ten, and say why.

        The quote and the paper go in beside the draft, because G1 and G2 of
        docs/PRD.md are claims about evidence and not about writing. A judge
        shown the draft alone would grade how the proposal reads, which is the
        partial-input baseline the ticket names.
        """
        ...


class LinkCheck(Protocol):
    def opens(self, url: str) -> bool | None:
        """Say whether a paper's page is there, or None for no answer."""
        ...


class Host(Protocol):
    def publish(self, site: SiteExport) -> list[pathlib.Path]:
        """Build the whole site and return the files written."""
        ...


@dataclasses.dataclass(frozen=True)
class Adapters:
    """Everything outside Fynd that one command touches.

    Two connections ride in the bundle, so that discover and publish keep the
    signature the ticket names.

    connection carries the work. The caller owns that transaction, and nothing
    in either command commits it, so a crashed run throws its rows away.

    bookkeeping carries the record of the run and the money it spent. It
    commits each statement on its own, because a record written inside the
    work's transaction would be rolled back with the work it describes, and
    then a failed run would leave nothing to read the next morning.
    """

    connection: psycopg.Connection
    bookkeeping: psycopg.Connection
    papers: PaperSearch
    full_text: FullText
    solutions: SolutionSearch
    models: Models
    links: LinkCheck
    host: Host


class NoSolutionSearch:
    """The solution search, until issue 10 builds one.

    It finds nothing, which is the truth: no service is asked. The writer is
    told so in a sentence by fynd.models, and a proposal page says the same
    thing to a reader, so the empty list is carried rather than hidden.
    """

    def search(self, gap: Gap) -> list[Solution]:
        return []


class NoHost:
    """The host a discovery run carries, which never publishes.

    A run writes ideas into the queue and stops, so the bundle it is given
    holds this. Publishing happens in its own command, through
    fynd.publish.ExportFolderHost, and reaching the host from inside a run
    would mean a half-finished run could change the public site.
    """

    def publish(self, site: SiteExport) -> list[pathlib.Path]:
        """
        Raises:
            NotImplementedError: Always. A run does not publish. Use
                `fynd publish <id>`, which carries the real host.
        """
        raise NotImplementedError(
            "A discovery run does not publish. Run `fynd publish <id>` to put "
            "one queued idea live, or fynd.stubs.StubHost in a test."
        )


def for_discovery(
    connection: psycopg.Connection,
    bookkeeping: psycopg.Connection,
    cache_dir: pathlib.Path,
    model_api_key: str | None = None,
) -> Adapters:
    """Build the bundle one real discovery run needs.

    Every seam a run touches is the real one: arXiv, the four full text
    routes, the link check and the four paid calls. The two a run never
    touches are not. The solution search finds nothing until issue 10, and
    the host refuses until issue 14, which is also when `live` below can
    answer at all.

    Args:
        connection: The open database connection the run writes through. The
            caller owns the transaction and nothing here commits it.
        bookkeeping: The connection that commits on its own, for the record
            of the run and what it spent.
        cache_dir: Where every answer from an outside service is kept, so a
            second run pays nothing to read the same paper again.
        model_api_key: The key the four paid calls are charged to, or None
            to read it from the environment.

    Returns:
        The bundle, ready to pass to discover.
    """
    # Imported here and not at the top of the file, because every one of
    # these modules imports the records above, and a top-level import would
    # close the circle.
    from fynd.arxiv import ArxivPaperSearch
    from fynd.checks import HttpLinkCheck
    from fynd.fulltext import every_route
    from fynd.models import AnthropicModels

    return Adapters(
        connection=connection,
        bookkeeping=bookkeeping,
        papers=ArxivPaperSearch(cache_dir / "arxiv-search"),
        full_text=every_route(cache_dir / "full-text"),
        solutions=NoSolutionSearch(),
        models=AnthropicModels(api_key=model_api_key),
        links=HttpLinkCheck(),
        host=NoHost(),
    )


def live(connection: psycopg.Connection, bookkeeping: psycopg.Connection) -> Adapters:
    """Build the bundle that talks to the real services.

    Args:
        connection: The open database connection the pipeline writes through.
        bookkeeping: The connection that commits on its own, for the record of
            the run and what it spent.

    Returns:
        The bundle of real adapters.

    Raises:
        NotImplementedError: Always, for now. Issues 6 to 14 fill in one
            adapter each, and this function is where each one is wired in.
            Four of the six are real, which are fynd.arxiv.ArxivPaperSearch
            from issue 5, fynd.fulltext.every_route from issue 6,
            fynd.checks.HttpLinkCheck from issue 8, and
            fynd.models.AnthropicModels, which answers all four of its methods
            after issue 12. A bundle needs all six whole, so this stays
            unavailable until the solution search of issue 10 and the host of
            issue 14 join them.
    """
    raise NotImplementedError(
        "The paper search, the full text fetch, the link check and all four "
        "paid calls are real, in fynd.arxiv, fynd.fulltext, fynd.checks and "
        "fynd.models. The solution search and the host are not. Use "
        "fynd.stubs.adapters to run the whole path with no outside service."
    )
