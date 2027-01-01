"""One promise per drop rule of the four free checks.

The failures these catch are a paid step that runs on a paper no check looked
at, and a drop that leaves nothing behind to count. Each test names the label
the paper ends with, because that label is what stops the next run repeating
the work.

The three checks that drop a whole paper are driven through discover, because
the promise is about a row in papers and a row in run_steps. The quote check
is tested on its own function: step 3 refuses to store a sentence it cannot
find, so by the time a run reaches step 4 on the path that read the paper
there is nothing left for check 2 to drop.
"""

import dataclasses
import datetime

from fynd import checks, stubs
from fynd.adapters import Gap
from fynd.pipeline import RETRY_AFTER_DAYS, SEARCH_YEARS, discover

OUTCOME = "SELECT outcome, retry_after FROM papers WHERE source_id = %s"


def step_rows(bookkeeping, run_id):
    """The steps of one run, as the next morning's replay would read them."""
    return bookkeeping.execute(
        "SELECT step, outcome, detail FROM run_steps "
        "WHERE discovery_run_id = %s ORDER BY started_at",
        (run_id,),
    ).fetchall()


class OldPaper:
    """A search service that answers with a paper older than the window."""

    def search(self, query, since_year):
        return [
            dataclasses.replace(
                stubs.StubPaperSearch().search(query, since_year)[0],
                year=datetime.datetime.now(datetime.UTC).year - SEARCH_YEARS - 1,
            )
        ]


class CountingModels(stubs.StubModels):
    """The stub models, counting the paid call a dropped paper must not make."""

    def __init__(self):
        self.gap_calls = 0

    def find_gap_sentences(self, full_text):
        self.gap_calls += 1
        return super().find_gap_sentences(full_text)


def test_a_paper_older_than_the_window_is_dropped_before_it_is_read(
    seeded, bookkeeping, tmp_path
):
    """A gap stated six years ago has usually been filled, so nothing is paid."""
    models = CountingModels()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=OldPaper(),
        models=models,
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["too_old"] == 1
    assert summary.step_counts["proposals"] == 0
    # The whole point of running check 1 before the fetch: the date was known
    # from the search, so no route was tried and no model was paid.
    assert models.gap_calls == 0
    assert summary.step_counts["unreadable"] == 0
    # This run's own quotes, and not every quote in the database. The table
    # holds real rows from real runs, and a count over the whole of it only
    # ever passed while the database was empty. (21 December)
    assert seeded.execute(
        "SELECT count(*) FROM quotes WHERE discovery_run_id = %s",
        (summary.run_id,),
    ).fetchone() == (0,)
    # No retry date, because a paper never gets younger and a later run must
    # skip it for good.
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == ("too_old", None)
    # The row says the year it read and the year it wanted, which is what the
    # replay of issue 27 shows a visitor.
    step, outcome, detail = step_rows(bookkeeping, summary.run_id)[-1]
    assert (step, outcome) == ("check_date", "too_old")
    assert detail["oldest"] - detail["year"] == 1


class AnotherPaperEntirely:
    """A fetch that reads a different document from the one asked for.

    This is the failure measured on 8 December: one of three free copies
    OpenAlex named was the authors' reply to the reviewers and not the paper.
    """

    def fetch(self, paper):
        return dataclasses.replace(
            stubs.StubFullText().fetch(paper),
            sections=(
                stubs.Section(
                    heading="5 Conclusion",
                    text=f"A study of rainfall in two valleys. {stubs.GAP_SENTENCE}",
                ),
            ),
        )


def test_a_paper_whose_text_is_not_that_paper_is_dropped(
    seeded, bookkeeping, tmp_path
):
    """The sentence is real, and it belongs to somebody else's paper."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), full_text=AnotherPaperEntirely()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["title_mismatch"] == 1
    assert summary.step_counts["proposals"] == 0
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == (
        "title_mismatch",
        None,
    )
    # The quote was stored before the title was checked, and its row goes with
    # the paper, because that sentence was taken out of a document this paper
    # is not. Scoped to this run, like the count above.
    assert seeded.execute(
        "SELECT count(*) FROM quotes WHERE discovery_run_id = %s",
        (summary.run_id,),
    ).fetchone() == (0,)
    assert summary.step_counts["quotes"] == 1
    step, outcome, _ = step_rows(bookkeeping, summary.run_id)[-1]
    assert (step, outcome) == ("check_title", "title_mismatch")


class DeadLink:
    """A link check that says the paper's own page is not there."""

    def opens(self, url):
        return False


def test_a_paper_whose_link_is_gone_is_dropped_and_waits(
    seeded, bookkeeping, tmp_path
):
    """A publisher moves its archive, so the link may be back in ninety days."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), links=DeadLink()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["link_dead"] == 1
    assert summary.step_counts["proposals"] == 0
    outcome, retry_after = seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone()
    assert outcome == "link_dead"
    # A range, because the database clock and this one are not the same clock.
    days = (retry_after - datetime.datetime.now(datetime.UTC)).days
    assert RETRY_AFTER_DAYS - 1 <= days <= RETRY_AFTER_DAYS


class UnreachableLink:
    """A link check that reached nobody, which says nothing about the paper."""

    def opens(self, url):
        return None


def test_a_link_nobody_answered_leaves_the_paper_waiting(
    seeded, bookkeeping, tmp_path
):
    """A timeout is a fact about the network, so the paper is not labelled."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), links=UnreachableLink()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["unreachable"] == 1
    assert summary.step_counts["link_dead"] == 0
    # Still pending, so the next run asks again, and no retry date is needed
    # because nothing was decided.
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == ("pending", None)


class NoGapSentences(stubs.StubModels):
    """A model that finds nothing missing in the paper it was given."""

    def find_gap_sentences(self, paper):
        return [], stubs.FREE


def test_a_paper_with_no_sentence_left_says_no_gap(seeded, bookkeeping, tmp_path):
    """Issue 7 read the paper and left this label for the check step to write."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=NoGapSentences()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["no_gap"] == 1
    assert summary.step_counts["quotes"] == 0
    # Readable and empty, which never changes, so there is no retry date.
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == ("no_gap", None)


class AnotherPaperWithNoGap:
    """The wrong document, and nothing in it reads as a gap sentence."""

    def fetch(self, paper):
        return dataclasses.replace(
            stubs.StubFullText().fetch(paper),
            sections=(
                stubs.Section(
                    heading=None, text="A study of rainfall in two valleys."
                ),
            ),
        )


def test_the_wrong_document_with_no_gap_is_a_title_mismatch(
    seeded, bookkeeping, tmp_path
):
    """no_gap would settle the real paper on evidence from another one."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        full_text=AnotherPaperWithNoGap(),
        models=NoGapSentences(),
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["title_mismatch"] == 1
    assert summary.step_counts["no_gap"] == 0
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == (
        "title_mismatch",
        None,
    )


def test_a_paper_that_passed_every_check_is_quoted_before_it_is_used(
    seeded, bookkeeping, tmp_path
):
    """The label a run that stops early leaves behind, so the quotes survive."""
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    # This run went on to write a proposal, so the paper ends as used. The
    # steps are the evidence that it was quoted first: every check wrote its
    # row before the route step ran.
    assert seeded.execute(OUTCOME, ("stub-paper-1",)).fetchone() == ("used", None)
    steps = [step for step, _, _ in step_rows(bookkeeping, summary.run_id)]
    assert steps.index("check_link") < steps.index("write_proposal")
    assert [step for step in steps if step.startswith("check_")] == [
        "check_date",
        # The field screen of issue 66, which is the fifth check and the only
        # one that costs money. It runs after the free date check and before
        # the fetch, so no run pays to read a paper about something else.
        "check_field",
        "check_quote",
        "check_title",
        "check_link",
    ]


def test_a_sentence_the_paper_does_not_hold_is_dropped_and_the_others_stay():
    """One bad sentence from a paper that has proved it holds real ones."""
    paper = "Future work should test whether these methods hold on photographs."
    gaps = [
        ("quote-that-is-there", Gap(sentence=paper, paper_section=None)),
        (
            "quote-that-is-not",
            Gap(
                sentence="Photographs from the air were never tested.",
                paper_section=None,
            ),
        ),
    ]

    kept, dropped = checks.quotes_in_the_paper(gaps, paper)

    assert [quote_id for quote_id, _ in kept] == ["quote-that-is-there"]
    assert [quote_id for quote_id, _ in dropped] == ["quote-that-is-not"]


def test_a_title_the_paper_never_says_fails_the_check():
    assert checks.title_is_in(
        "Crop disease detection in three fields",
        "crop disease detection in three fields we measured it by hand",
    )
    assert not checks.title_is_in(
        "Crop disease detection in three fields",
        "A study of rainfall in two valleys",
    )
    # The two artefacts of a parsed PDF, which are a title broken across a
    # line and a ligature where the author typed two letters. Both used to
    # drop the paper for good, and the paper was the right one.
    assert checks.title_is_in(
        "Crop disease detection in three fields",
        "Crop dis-\nease detection in three fields",
    )
    assert checks.title_is_in(
        "Deep learning for crop disease classification",
        "Deep learning for crop disease classi\ufb01cation 1 Introduction",
    )
    # A title in a script that leaves no letters to compare cannot be checked,
    # and a check that cannot run must not drop a paper.
    assert checks.title_is_in("作物病害の検出", "crop disease detection")


def test_only_a_page_the_server_says_is_gone_is_a_dead_link():
    """A publisher that refuses a scripted request has said nothing about the
    paper, and a paper buried for ninety days on a 403 is a paper lost."""
    answers = {
        "https://example.org/moved": 301,
        "https://example.org/here": 200,
        "https://example.org/gone": 404,
        "https://example.org/withdrawn": 410,
        "https://example.org/forbidden": 403,
        "https://example.org/no-head": 405,
        "https://example.org/too-fast": 429,
        "https://example.org/broken": 500,
    }
    check = checks.HttpLinkCheck(status_of=answers.__getitem__, pause_seconds=0)

    assert check.opens("https://example.org/here") is True
    assert check.opens("https://example.org/moved") is True
    assert check.opens("https://example.org/gone") is False
    assert check.opens("https://example.org/withdrawn") is False
    for refused in ("forbidden", "no-head", "too-fast", "broken"):
        assert check.opens(f"https://example.org/{refused}") is None


def test_a_server_that_drops_the_connection_decides_nothing():
    """RemoteDisconnected is no URLError, and one escaping would end the run."""

    def closes_the_connection(url):
        raise ConnectionResetError("the server hung up")

    check = checks.HttpLinkCheck(status_of=closes_the_connection, pause_seconds=0)

    assert check.opens("https://example.org/rude") is None


class WholePaperClaimModels(stubs.StubModels):
    """A writer that says what the paper as a whole stopped at.

    The sentence is one of the eighteen drafts graded on 26 December, word for
    word, and the judge call counts the money the check has to save.
    """

    def __init__(self):
        self.judge_calls = 0

    def write_proposal(self, gap, solutions):
        draft, cost = super().write_proposal(gap, solutions)
        return (
            dataclasses.replace(
                draft,
                how_it_differs="The paper only states that this practice is "
                "not digitised; it stops at naming the problem. This project "
                "builds the record format and the entry tool instead.",
            ),
            cost,
        )

    def judge(self, draft, gap, paper):
        self.judge_calls += 1
        return super().judge(draft, gap, paper)


def test_a_claim_about_the_whole_paper_is_rejected_before_the_judge_is_paid(
    seeded, bookkeeping, tmp_path
):
    """The fault that cost five of the owner's keeps on 26 December."""
    models = WholePaperClaimModels()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=models
    )

    summary = discover("test-domain", adapters)

    assert models.judge_calls == 0
    assert summary.step_counts["whole_paper_claim"] == 1
    assert summary.step_counts["rejected"] == 1
    status, reason = seeded.execute(
        "SELECT status, reject_reason FROM proposals ORDER BY id"
    ).fetchone()
    assert status == "rejected"
    # The words that tripped it, so the pile says what was wrong.
    assert "the paper only states" in reason.lower()
    steps = [step for step, _, _ in step_rows(bookkeeping, summary.run_id)]
    assert "judge" not in steps
    assert "whole_paper_claim" in steps


def test_the_check_reads_the_subject_and_not_the_word_stops():
    """A sentence about the project is not a claim about the paper."""
    # Every draft quoted here is from the eighteen, word for word.
    assert checks.claims_about_the_whole_paper(
        "The paper names these two things as unsolved and stops there."
    )
    assert checks.claims_about_the_whole_paper(
        "This project does two things the paper stops short of."
    )
    # The owner kept this one, and the first wording of the pattern rejected
    # it. The words belong to the one sentence the writer was shown, which is
    # the claim goal three of docs/PRD.md asks for.
    assert (
        checks.claims_about_the_whole_paper(
            "The paper's sentence names three faults in plain language models "
            "but stops at naming them."
        )
        is None
    )
    # "work" and "sentence" are not the paper. The writer's own instructions
    # name the existing work, so a pattern that read them would fire on the
    # field's own wording.
    assert (
        checks.claims_about_the_whole_paper(
            "This work does not exist as software yet."
        )
        is None
    )
    assert (
        checks.claims_about_the_whole_paper(
            "This project stops at measuring and planning; it makes no claim "
            "that the cheaper versions work as well."
        )
        is None
    )
    assert (
        checks.claims_about_the_whole_paper(
            "It reads photographs taken from the air, which the existing "
            "phone apps cannot do."
        )
        is None
    )
