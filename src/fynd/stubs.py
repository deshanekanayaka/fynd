"""Fake versions of the six outside services, so a test or a trial run needs
no network and gets the same answer every time.
"""

import decimal
import pathlib
import re
from html import escape

from fynd.adapters import (
    Adapters,
    FieldVerdict,
    FullTextResult,
    Gap,
    JudgeVerdict,
    ModelCost,
    Paper,
    ProposalDraft,
    Section,
    SiteExport,
    Solution,
)

# The one sentence the stub pipeline treats as a gap. The stub full text holds
# it word for word, so check 2 of issue 8, which looks for the quote in the
# paper, can pass against these stubs with no change to them.
GAP_SENTENCE = (
    "Future work should test whether these methods hold on photographs taken "
    "from the air."
)

# The title of the one paper the stub search finds. It is a constant because
# the stub full text below has to carry the same words: check 3 of issue 8
# asks whether the paper's own words hold the title the search service
# recorded, and a real paper's first page does. Two spellings of it here would
# make every stub run drop its only paper as a title mismatch.
PAPER_TITLE = "Crop disease detection in three fields"

# The category the stub paper carries, which the stub run maps into a research
# domain. cs.CV, because this is crop disease work and that is what both real
# crop disease queries returned nine times each on 14 December. An unmapped
# category here would make every stub run produce 'other'.
PAPER_CATEGORY = "cs.CV"

# The abstract the stub search sends, which the field screen of issue 66 reads
# beside the title. It says what the title says, so a reader of a stub run sees
# the same paper in both places. A paper with no abstract takes the other path
# through the screen, and a test hands that in itself.
PAPER_ABSTRACT = (
    "We measured crop disease detection in three fields by hand, and report "
    "what an automatic detector missed in each of them."
)

# Three parts, so the walking skeleton runs the section path rather than the
# one-part path a PDF takes. The gap sentence sits in the last one, which is
# what lets a test prove the section was worked out and not guessed. The first
# one is the title page, which carries no heading, as a real one does not.
SECTIONS = (
    Section(heading=None, text=PAPER_TITLE),
    Section(
        heading="1 Introduction",
        text="We measured crop disease in three fields by hand.",
    ),
    Section(
        heading="5 Conclusion",
        text=f"{GAP_SENTENCE} We leave that question open.",
    ),
)

# Nothing is paid for, so every stub call costs nothing and takes no time.
FREE = ModelCost(
    model="stub",
    tokens_in=0,
    tokens_out=0,
    cost_gbp=decimal.Decimal(0),
    duration_ms=0,
)


class StubPaperSearch:
    """Finds the same one paper every time."""

    def search(self, query: str, since_year: int) -> list[Paper]:
        return [
            Paper(
                source_id="stub-paper-1",
                title=PAPER_TITLE,
                authors=("Ada Lovelace", "Alan Turing"),
                year=since_year + 1,
                url="https://example.org/papers/stub-paper-1",
                category=PAPER_CATEGORY,
                abstract=PAPER_ABSTRACT,
            )
        ]


class StubFullText:
    """Returns a short text that holds the stub gap sentence."""

    def fetch(self, paper: Paper) -> FullTextResult | None:
        return FullTextResult(
            sections=SECTIONS, route="stub", source_url=paper.url
        )


class StubSolutionSearch:
    """Finds the same one existing solution every time."""

    def search(self, gap: Gap) -> list[Solution]:
        return [
            Solution(
                name="LeafCheck",
                url="https://example.org/leafcheck",
                kind="mobile app",
            )
        ]


class StubModels:
    """Answers every model call with a fixed value and no cost."""

    # No prompt ran, so the quote says so rather than naming a real one.
    gap_prompt_version = "stub"
    field_prompt_version = "stub"

    def is_about_field(
        self, paper: Paper, field: str, meaning: str
    ) -> tuple[FieldVerdict, ModelCost]:
        # Yes to every paper, so a stub run reaches the proposal it came for.
        # A stub that said no would make every test of the happy path read an
        # empty queue.
        return (
            FieldVerdict(
                is_about=True,
                reason="the abstract is about the field this run searches",
            ),
            FREE,
        )

    def find_gap_sentences(self, paper: str) -> tuple[list[str], ModelCost]:
        return [GAP_SENTENCE], FREE

    def write_proposal(
        self, gap: Gap, solutions: list[Solution]
    ) -> tuple[ProposalDraft, ModelCost]:
        return (
            ProposalDraft(
                title="Spot crop disease from drone photographs",
                problem="A large farm cannot inspect every row of plants by hand.",
                how_it_differs="It reads photographs taken from the air, "
                "which the existing phone apps cannot do.",
                getting_started="Start with a public set of labelled crop "
                "photographs and a small image classifier.",
            ),
            FREE,
        )

    def plain_summary(self, sentence: str) -> tuple[str, ModelCost]:
        return (
            "Nobody has checked yet whether this works on photos taken from above.",
            FREE,
        )

    def judge(
        self, draft: ProposalDraft, gap: Gap, paper: Paper
    ) -> tuple[JudgeVerdict, ModelCost]:
        # Eight, which is above the cut line, so a stub run leaves its one
        # proposal queued. A stub that scored below the line would make every
        # test of the happy path read a rejected row.
        return (
            JudgeVerdict(
                score=decimal.Decimal(8),
                reason="the quote states the gap, the link opens, and how it "
                "differs is concrete",
            ),
            FREE,
        )


class StubLinks:
    """Says that every paper's page still opens, and asks nobody."""

    def opens(self, url: str) -> bool | None:
        return True


class StubHost:
    """Writes the site to a local folder instead of to the internet."""

    def __init__(self, root: pathlib.Path):
        self.root = pathlib.Path(root)

    def publish(self, site: SiteExport) -> list[pathlib.Path]:
        """Write the homepage, one page per domain and one page per proposal.

        Args:
            site: Everything the site shows.

        Returns:
            The files written, homepage first.
        """
        # The host decides the page set, which is why the seam takes the whole
        # site. For one proposal in one domain that is three files.
        written = [self._write("index.html", "Fynd", site.proposals)]
        for domain in site.domains:
            in_domain = []
            for proposal in site.proposals:
                if proposal.problem_domain == domain:
                    in_domain.append(proposal)
            written.append(
                self._write(f"domains/{_file_name(domain)}.html", domain, in_domain)
            )
        for proposal in site.proposals:
            written.append(
                self._write(
                    f"proposals/{_file_name(proposal.id)}.html",
                    proposal.title,
                    [proposal],
                )
            )
        return written

    def _write(
        self,
        relative_path: str,
        heading: str,
        proposals: "list | tuple",
    ) -> pathlib.Path:
        """Write one page listing some proposals, and return its path.

        Args:
            relative_path: Where the page goes under the host's folder.
            heading: The h1 of the page.
            proposals: The proposals the page lists.

        Returns:
            The path written.
        """
        # Every value on a page comes from the database or from a model, so
        # every one is escaped. A paper title holding & or < is ordinary, and
        # unescaped model text could put a tag on the page.
        lines = [f"<h1>{escape(heading)}</h1>"]
        for proposal in proposals:
            # The proposal's own page already carries its title as the heading.
            if proposal.title != heading:
                lines.append(f"<h2>{escape(proposal.title)}</h2>")
            lines.append(f"<p>{escape(proposal.problem)}</p>")
            for quote in proposal.quotes:
                lines.append(f"<blockquote>{escape(quote.sentence)}</blockquote>")
                lines.append(f"<p>{escape(quote.plain_summary)}</p>")
                lines.append(
                    f'<p><a href="{escape(quote.paper_url)}">'
                    f"{escape(quote.paper_title)}</a></p>"
                )
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines))
        return path


def _file_name(value: str) -> str:
    """Turn a name into a file name, so "computer vision" has no space in it.

    Anything that is not a letter, a digit or a dash becomes a dash, so a
    domain name holding a slash or a dot cannot send the file outside the
    host's folder.
    """
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def adapters(connection, bookkeeping, root: pathlib.Path) -> Adapters:
    """Build the bundle of stubs.

    Args:
        connection: The open database connection the pipeline writes through.
        bookkeeping: The connection that commits on its own, for the record of
            the run and what it spent.
        root: The folder the stub host writes its pages into.

    Returns:
        The bundle, ready to pass to discover or to publish.
    """
    return Adapters(
        connection=connection,
        bookkeeping=bookkeeping,
        papers=StubPaperSearch(),
        full_text=StubFullText(),
        solutions=StubSolutionSearch(),
        models=StubModels(),
        links=StubLinks(),
        host=StubHost(root),
    )
