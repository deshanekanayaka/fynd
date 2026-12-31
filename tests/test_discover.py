"""The two promises the discovery seam keeps.

A run with the stubs stores one paper, one quote and one proposal, and the run
row holds both a start time and a finish time. A run that dies keeps its
record and nothing else. The defects these catch are a step that stops writing
its row, and a failure record written where the rollback takes it away.
"""

import dataclasses
import datetime
import decimal
import urllib.error

import pytest

from fynd import stubs
from fynd.adapters import (
    FieldVerdict,
    Gap,
    JudgeVerdict,
    ModelCost,
    for_discovery,
)
from fynd.arxiv import ArxivPaperSearch
from fynd.checks import HttpLinkCheck
from fynd.cli import FETCH_RATE, main, read_queue
from fynd.models import AnthropicModels, EmptyAnswer, ModelUnreachable
from fynd.pipeline import (
    JUDGE_TRIES,
    LOWEST_SCORE_KEPT,
    PROPOSAL_LIMIT,
    RETRY_AFTER_DAYS,
    SEARCH_YEARS,
    SETTLED_OUTCOMES,
    RunRefused,
    discover,
    monthly_cap_gbp,
    new_id,
    papers_with_stored_gaps,
    record_cost,
    refuse_without_research_domains,
    spent_this_month,
    start_run,
    stored_gaps,
)

ROWS = """
SELECT
  (SELECT count(*) FROM papers WHERE source_id = 'stub-paper-1'),
  (SELECT count(*) FROM quotes WHERE discovery_run_id = %(run)s),
  (SELECT count(*) FROM proposals WHERE discovery_run_id = %(run)s)
"""


def test_a_stub_run_stores_one_paper_one_quote_and_one_proposal(
    seeded, bookkeeping, tmp_path
):
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert summary.status == "finished"
    assert summary.step_counts == {
        "papers": 1,
        "skipped": 0,
        "unreadable": 0,
        "unreachable": 0,
        "quotes": 1,
        # Sentences the model claimed and the paper does not hold.
        "invented": 0,
        # The four free checks dropped nothing: the stub paper is recent, its
        # text holds both its title and its gap sentence, and its link opens.
        "too_old": 0,
        "title_mismatch": 0,
        "link_dead": 0,
        "no_gap": 0,
        "quotes_dropped": 0,
        # The field screen said yes, so nothing was dropped for being about
        # something else, and nothing was left unanswered.
        "off_topic": 0,
        "unscreened": 0,
        "capped_by_money": 0,
        "proposals": 1,
        # One paper, one idea, which is the rule a run follows now.
        "papers_with_ideas": 1,
        # The stub judge scores 8, which clears the cut line, so the one
        # proposal is queued rather than rejected.
        "rejected": 0,
        "unscored": 0,
        # The stub draft says nothing about the paper as a whole, so the
        # free check before the judge dropped nothing.
        "whole_paper_claim": 0,
        # The stub paper carries cs.CV, which fynd.domains holds, so nothing
        # fell through to 'other'.
        "unmapped_category": 0,
        # No stop fired, so the next run searches from this run's year.
        "capped": 0,
    }
    assert seeded.execute(ROWS, {"run": summary.run_id}).fetchone() == (1, 1, 1)

    started_at, finished_at, step_counts = seeded.execute(
        "SELECT started_at, finished_at, step_counts FROM discovery_runs WHERE id = %s",
        (summary.run_id,),
    ).fetchone()
    assert started_at is not None
    assert finished_at is not None
    assert step_counts == summary.step_counts

    # The proposal waits for review by hand, which is what queued means.
    assert seeded.execute(
        "SELECT status FROM proposals WHERE id = %s", (summary.proposal_ids[0],)
    ).fetchone() == ("queued",)


def test_a_run_writes_down_its_own_story(seeded, bookkeeping, tmp_path):
    """Issue 27 replays these rows, so a step with no row cannot be replayed."""
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    # Read through the other connection, so the rows are the committed ones a
    # replay would find the next morning.
    steps = bookkeeping.execute(
        "SELECT step, query, outcome FROM run_steps "
        "WHERE discovery_run_id = %s ORDER BY started_at",
        (summary.run_id,),
    ).fetchall()

    assert [step for step, _, _ in steps] == [
        "search",
        # The four free checks of issue 8, cheapest first, and each one writes
        # its own row because the replay shows the reason and not only the
        # verdict. Check 1 needs no words, so it runs before the fetch and
        # before the paid call, and the other three run after them.
        "check_date",
        # Check 5, which is the first one that costs money: a model says
        # whether the paper is about the field the run is searching. It runs
        # after the free date check and before the fetch, so no run pays to
        # read a paper about something else. (issue 66)
        "check_field",
        "full_text",
        "find_gap_sentences",
        "check_quote",
        "check_title",
        "check_link",
        "existing_solutions",
        "write_proposal",
        "judge",
        "route",
    ]
    # The search step says which seed query it ran. The others run none.
    assert steps[0] == ("search", "crop disease detection", "searched")

    # Every step after the search names the paper it acted on, because the
    # replay of #27 shows a story about papers.
    named = bookkeeping.execute(
        "SELECT step, paper_id FROM run_steps WHERE discovery_run_id = %s "
        "AND step <> 'search' ORDER BY started_at",
        (summary.run_id,),
    ).fetchall()
    assert all(paper_id is not None for _, paper_id in named)


class ManyPapers:
    """A search that finds more papers than a run is allowed to read."""

    def __init__(self, count: int):
        self.count = count
        self.asked_for: list[int] = []

    def search(self, query, since_year):
        self.asked_for.append(since_year)
        return [
            dataclasses.replace(
                stubs.StubPaperSearch().search(query, since_year)[0],
                source_id=f"many-paper-{number}",
            )
            for number in range(self.count)
        ]


def test_a_run_reads_no_more_papers_than_its_limit(seeded, bookkeeping, tmp_path):
    """The safety net, for a seed query that returns papers and yields nothing."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), papers=ManyPapers(30)
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["papers"] == 30
    # Step 3 stops once the run holds the gaps it came for, so it pays for
    # four papers and not for twenty.
    assert summary.step_counts["quotes"] == PROPOSAL_LIMIT
    assert summary.step_counts["capped"] == 1


def test_a_run_stops_at_the_proposal_it_came_for(seeded, bookkeeping, tmp_path):
    """The goal stop, which fires before the safety net on a healthy run."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), papers=ManyPapers(10)
    )

    summary = discover("test-domain", adapters)

    assert len(summary.proposal_ids) == PROPOSAL_LIMIT
    assert summary.step_counts["proposals"] == PROPOSAL_LIMIT


def test_a_second_run_searches_from_the_year_of_the_first(
    seeded, bookkeeping, tmp_path
):
    """A finished run moves the window, so the next run reads less."""
    papers = ManyPapers(1)
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), papers=papers
    )

    discover("test-domain", adapters)
    discover("test-domain", adapters)

    first, second = papers.asked_for
    assert first == datetime.datetime.now(datetime.UTC).year - SEARCH_YEARS
    assert second == datetime.datetime.now(datetime.UTC).year


class CountingModels(stubs.StubModels):
    """The stub models, counting the paid call this run should not make."""

    def __init__(self):
        self.gap_calls = 0

    def find_gap_sentences(self, full_text):
        self.gap_calls += 1
        return super().find_gap_sentences(full_text)


def test_a_paper_with_unused_quotes_is_not_read_again(seeded, bookkeeping, tmp_path):
    """An earlier run stopped before it used them, so this run reuses them."""
    paper_id = "paper-with-quotes"
    seeded.execute(
        "INSERT INTO papers (id, source_id, title, authors, year, url) "
        "VALUES (%s, 'stub-paper-1', 'A paper read last time', "
        "ARRAY['Ada Lovelace'], 2026, 'https://example.org/p')",
        (paper_id,),
    )
    earlier_run = "run-that-stopped"
    seeded.execute(
        "INSERT INTO discovery_runs (id, problem_domain, status) "
        "VALUES (%s, 'test-domain', 'finished')",
        (earlier_run,),
    )
    seeded.execute(
        "INSERT INTO quotes (id, paper_id, sentence, discovery_run_id) "
        "VALUES ('quote-left-over', %s, %s, %s)",
        (paper_id, stubs.GAP_SENTENCE, earlier_run),
    )
    models = CountingModels()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=models
    )

    summary = discover("test-domain", adapters)

    # No paper was read, and no model was paid to find a gap in it.
    assert models.gap_calls == 0
    assert summary.step_counts["quotes"] == 0
    # The stored quote became the proposal instead.
    assert seeded.execute(
        "SELECT quote_id FROM proposal_quotes WHERE proposal_id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == ("quote-left-over",)


class NothingReadable:
    """A full text seam that can read none of the papers it is given."""

    def fetch(self, paper):
        return None


def test_a_paper_nobody_could_read_says_so_and_waits(seeded, bookkeeping, tmp_path):
    """A 404 today may be a readable paper in ninety days, so it is not lost."""
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), full_text=NothingReadable()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["unreadable"] == 1
    assert summary.step_counts["proposals"] == 0
    outcome, retry_after = seeded.execute(
        "SELECT outcome, retry_after FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone()
    assert outcome == "unreadable"
    # The row says which paper, so the replay of issue 27 can tell the
    # reader which paper the run dropped. It names no route, because every
    # route was tried and none of them read it.
    step, paper_id, detail = bookkeeping.execute(
        "SELECT step, paper_id, detail FROM run_steps "
        "WHERE discovery_run_id = %s AND outcome = 'unreadable'",
        (summary.run_id,),
    ).fetchone()
    assert step == "full_text"
    assert paper_id is not None
    assert detail == {"found": False}
    # A range, because the database clock and this one are not the same clock.
    days = (retry_after - datetime.datetime.now(datetime.UTC)).days
    assert RETRY_AFTER_DAYS - 1 <= days <= RETRY_AFTER_DAYS


class FallingOverModels(stubs.StubModels):
    """The stub models, except that the last paid step dies."""

    def judge(self, draft, gap, paper):
        raise RuntimeError("the judge fell over")


def test_a_failed_run_keeps_its_record_and_nothing_else(seeded, bookkeeping, tmp_path):
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=FallingOverModels()
    )

    with pytest.raises(RuntimeError):
        discover("test-domain", adapters)

    # Read through the other connection, which cannot see a row the work
    # transaction has not committed. Whatever it can see was committed on its
    # own, which is the promise.
    run_id, status, failure_reason, step_counts = bookkeeping.execute(
        "SELECT id, status, failure_reason, step_counts FROM discovery_runs "
        "WHERE problem_domain = 'test-domain'"
    ).fetchone()
    assert status == "failed"
    assert failure_reason == "the judge fell over"
    # The counts say how far the run got, so the next morning the record alone
    # answers the question.
    assert step_counts == {
        "papers": 1,
        "skipped": 0,
        "unreadable": 0,
        "unreachable": 0,
        "quotes": 1,
        # Sentences the model claimed and the paper does not hold. The stub
        # quotes the paper properly, so this is zero.
        "invented": 0,
        # The paper passed all four free checks, and then the judge fell over.
        "too_old": 0,
        "title_mismatch": 0,
        "link_dead": 0,
        "no_gap": 0,
        "quotes_dropped": 0,
        # The field screen said yes, so the run reached the judge at all.
        "off_topic": 0,
        "unscreened": 0,
        # The stub spends nothing, so the month's cap never fires.
        "capped_by_money": 0,
        "proposals": 0,
        # The judge fell over before a proposal was kept, so no paper gave
        # this run an idea.
        "papers_with_ideas": 0,
        "rejected": 0,
        "unscored": 0,
        "whole_paper_claim": 0,
        # The run died at the judge, which is the step before the one that
        # reads the category, so nothing was mapped either way.
        "unmapped_category": 0,
        "capped": 0,
    }

    # And nothing else. The work is thrown away, because half an idea in the
    # database is worse than no idea.
    assert bookkeeping.execute(
        "SELECT count(*) FROM quotes WHERE discovery_run_id = %s", (run_id,)
    ).fetchone() == (0,)

    # The step that died says so, so the replay ends where the run broke.
    assert bookkeeping.execute(
        "SELECT step, outcome FROM run_steps WHERE discovery_run_id = %s "
        "ORDER BY started_at DESC LIMIT 1",
        (run_id,),
    ).fetchone() == ("judge", "failed")


def test_the_fetch_rate_is_one_query(rolled_back):
    """The number issue 6 is measured by: the share each route read."""
    before = dict(rolled_back.execute(FETCH_RATE).fetchall())
    for source_id, route, outcome in [
        ("rate-1", "arxiv html", "used"),
        ("rate-2", "arxiv html", "no_gap"),
        ("rate-3", "pubmed central xml", "used"),
        ("rate-4", "repository pdf", "used"),
        ("rate-5", None, "unreadable"),
        ("rate-6", None, "unreadable"),
        # Rejected on its year, so no route was ever tried and it belongs in
        # neither count.
        ("rate-7", None, "too_old"),
    ]:
        rolled_back.execute(
            "INSERT INTO papers (id, source_id, title, authors, year, url, "
            "full_text_source, outcome) "
            "VALUES (%s, %s, 'A paper', '{}', 2026, 'https://x', %s, %s)",
            (new_id(), source_id, route, outcome),
        )

    # The difference these seven rows make, and not the whole table. Real
    # runs put real papers in it, and an assertion on the total only ever
    # passed while the database was empty. (21 December)
    after = dict(rolled_back.execute(FETCH_RATE).fetchall())
    assert {
        route: after.get(route, 0) - before.get(route, 0)
        for route in ["arxiv html", "dropped", "pubmed central xml", "repository pdf"]
    } == {
        "arxiv html": 2,
        "dropped": 2,
        "pubmed central xml": 1,
        "repository pdf": 1,
    }


class InventingModels(stubs.StubModels):
    """The stub models, except that the gap step rewords the sentence.

    This is the failure the whole ticket exists for: a model that hands back a
    sentence the paper does not hold, word for word.
    """

    def find_gap_sentences(self, paper):
        return [
            stubs.GAP_SENTENCE,
            "Photographs from the air were never tested in this work.",
        ], stubs.FREE


def test_a_quote_records_the_section_the_code_found_it_in(
    seeded, bookkeeping, tmp_path
):
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    sentence, section, char_start, source_copy, prompt_version, model = seeded.execute(
        "SELECT sentence, paper_section, char_start, source_copy, prompt_version, "
        "model FROM quotes WHERE discovery_run_id = %s",
        (summary.run_id,),
    ).fetchone()

    assert sentence == stubs.GAP_SENTENCE
    # The stub paper puts the gap sentence in its second part, and nothing
    # asked the model which part that was.
    assert section == "5 Conclusion"
    # Far enough in to prove the position is the sentence's own and not zero.
    assert char_start > 0
    assert source_copy == "https://example.org/papers/stub-paper-1"
    # The stub ran no prompt and no model, and the row says so rather than
    # naming one that never ran.
    assert (prompt_version, model) == ("stub", "stub")


def test_a_reworded_sentence_is_dropped_and_counted(seeded, bookkeeping, tmp_path):
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=InventingModels()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["quotes"] == 1
    assert summary.step_counts["invented"] == 1
    kept = seeded.execute(
        "SELECT sentence FROM quotes WHERE discovery_run_id = %s",
        (summary.run_id,),
    ).fetchall()
    assert kept == [(stubs.GAP_SENTENCE,)]


def test_a_run_stops_when_the_month_has_already_spent_the_cap(
    seeded, bookkeeping, tmp_path, monkeypatch
):
    # The promise issue 4 named and never proved. The cap is a monthly sum
    # across runs, so a run that starts after the month is spent buys nothing,
    # even though it has spent nothing itself.
    monkeypatch.setenv("FYND_MONTHLY_CAP_GBP", "0.50")
    # Whatever real runs have already spent this month, which this test adds
    # a pound to. Read first, because the cap is a running total and not a
    # number that starts at nought. (21 December)
    before = spent_this_month(bookkeeping)
    earlier_run = start_run(bookkeeping, "test-domain")
    record_cost(
        bookkeeping,
        earlier_run,
        "find_gap_sentences",
        ModelCost(
            model="claude-haiku-4-5",
            tokens_in=11000,
            tokens_out=600,
            cost_gbp=decimal.Decimal("1.00"),
            duration_ms=900,
        ),
    )

    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert summary.step_counts["capped_by_money"] == 1
    assert summary.step_counts["capped"] == 1
    # Stopped before the call, so no quote and no proposal was paid for.
    assert summary.step_counts["quotes"] == 0
    assert summary.proposal_ids == []
    # Compared in pence. Postgres keeps more digits than Python's decimal
    # arithmetic does by default, so adding the two in Python rounds the
    # total and an exact comparison fails on a sum that is really equal.
    assert round(summary.spent_this_month_gbp - before, 2) == decimal.Decimal("1.00")


def test_a_spent_month_buys_no_field_screen_either(
    seeded, bookkeeping, tmp_path, monkeypatch
):
    # The field screen of issue 66 is now the first paid call of the loop, and
    # it sits in front of the money stop the gap step carries. Without its own
    # stop a run that starts with the cap already spent would pay to screen
    # every paper the search offered.
    monkeypatch.setenv("FYND_MONTHLY_CAP_GBP", "0.50")
    earlier_run = start_run(bookkeeping, "test-domain")
    record_cost(
        bookkeeping,
        earlier_run,
        "find_gap_sentences",
        ModelCost(
            model="claude-haiku-4-5",
            tokens_in=11000,
            tokens_out=600,
            cost_gbp=decimal.Decimal("1.00"),
            duration_ms=900,
        ),
    )

    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert summary.step_counts["capped_by_money"] == 1
    # No paper was answered about, in either direction, so no screen was paid
    # for and no relevance row was written.
    assert summary.step_counts["off_topic"] == 0
    assert summary.step_counts["unscreened"] == 0
    screened = bookkeeping.execute(
        "SELECT count(*) FROM model_calls "
        "WHERE discovery_run_id = %s AND step = 'check_field'",
        (summary.run_id,),
    ).fetchone()
    assert screened == (0,)


def test_a_run_reports_what_the_month_has_spent(seeded, bookkeeping, tmp_path):
    before = spent_this_month(bookkeeping)

    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    # The stubs are free, so the month's total is exactly what it was before
    # this run. Read and not assumed to be nought: real runs spend real money
    # into the same table. (21 December)
    assert summary.spent_this_month_gbp == before
    assert summary.step_counts["capped_by_money"] == 0


def test_the_spend_command_says_what_is_left_of_the_cap(
    bookkeeping, monkeypatch, capsys
):
    # One number a person reads before starting a run by hand.
    monkeypatch.setenv("FYND_MONTHLY_CAP_GBP", "10")

    assert main(["spend"]) == 0

    printed = capsys.readouterr().out
    assert "of a cap of 10.00" in printed
    assert "pounds left" in printed


def test_the_research_domain_is_read_off_the_paper_and_not_out_of_the_draft(
    seeded, bookkeeping, tmp_path
):
    # The 14 December decision. The stub paper carries cs.CV and the stub
    # writer names no domain at all, so a 'computer vision' row here can only
    # have come from the category.
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert seeded.execute(
        "SELECT p.research_domain, papers.category "
        "FROM proposals p "
        "JOIN proposal_quotes pq ON pq.proposal_id = p.id "
        "JOIN quotes q ON q.id = pq.quote_id "
        "JOIN papers ON papers.id = q.paper_id "
        "WHERE p.id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == ("computer vision", "cs.CV")


def test_the_problem_domain_stays_the_one_the_run_was_started_on(
    seeded, bookkeeping, tmp_path
):
    # The other half of the same decision. The run's domain is a search scope,
    # and it is the only answer stored, so nothing can overrule it per paper.
    summary = discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert seeded.execute(
        "SELECT problem_domain FROM proposals WHERE id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == ("test-domain",)


class PaperInBiology:
    """The stub search, with a category the mapping does not hold.

    q-bio.QM is a real arXiv category and it came back seven times on the crop
    disease queries on 14 December, so this is a case that happens.
    """

    def search(self, query: str, since_year: int):
        return [
            dataclasses.replace(
                stubs.StubPaperSearch().search(query, since_year)[0],
                category="q-bio.QM",
            )
        ]


def test_a_category_nobody_mapped_becomes_other_and_is_counted(
    seeded, bookkeeping, tmp_path
):
    # The counter the 14 December entry watches. Without the 'other' row the
    # foreign key would refuse this proposal after two paid calls were made.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    adapters = dataclasses.replace(adapters, papers=PaperInBiology())

    summary = discover("test-domain", adapters)

    assert summary.step_counts["unmapped_category"] == 1
    assert summary.step_counts["proposals"] == 1
    assert seeded.execute(
        "SELECT research_domain FROM proposals WHERE id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == ("other",)


class EmptyResearchDomains:
    """A connection whose research_domains table holds nothing."""

    def execute(self, query, params=None):
        return self

    def fetchall(self):
        return []


def test_a_run_refuses_before_it_pays_when_the_names_were_never_seeded():
    # `fynd migrate` writes the column and `fynd seed` writes the names, so a
    # database that had only the first one holds neither. Asking at the end
    # would mean a foreign key violation at step 9, after the writer and the
    # summary had both been charged for.
    with pytest.raises(RunRefused) as refusal:
        refuse_without_research_domains(EmptyResearchDomains())
    assert "fynd seed" in str(refusal.value)


def test_a_paper_seen_again_is_given_the_category_it_was_missing(
    seeded, bookkeeping, tmp_path
):
    # Every paper row written before migration 007 holds no category. The raw
    # value is the only reason that column exists, so a later remapping has to
    # be able to find these rows. Without the backfill they stay empty for
    # good, and an UPDATE over 'stat.AP' would silently skip them.
    seeded.execute(
        "INSERT INTO papers (id, source_id, title, authors, year, url) "
        "VALUES (%s, 'stub-paper-1', %s, '{Ada Lovelace}', 2025, %s)",
        (new_id(), stubs.PAPER_TITLE, "https://example.org/papers/stub-paper-1"),
    )
    assert seeded.execute(
        "SELECT category FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == (None,)

    discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert seeded.execute(
        "SELECT category FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == (stubs.PAPER_CATEGORY,)


# The judge of issue 12 leaves a proposal in one of three piles, and the two
# classes below are the two piles the stub judge never reaches.


class HarshJudge(stubs.StubModels):
    """The stub models, with a judge that scores below the cut line."""

    REASON = "the quote names the field the paper is in, not a gap"

    def judge(self, draft, gap, paper):
        return (
            JudgeVerdict(score=LOWEST_SCORE_KEPT - 1, reason=self.REASON),
            stubs.FREE,
        )


class SilentJudge(stubs.StubModels):
    """The stub models, with a judge that answers with no number, every try."""

    def __init__(self):
        self.tries = 0

    def judge(self, draft, gap, paper):
        self.tries += 1
        raise EmptyAnswer("the judge returned no answer", PAID)


# A cost that is not zero, so a test can tell a recorded try apart from the
# free stub calls around it.
PAID = ModelCost(
    model="claude-opus-5",
    tokens_in=1200,
    tokens_out=0,
    cost_gbp=decimal.Decimal("0.01"),
    duration_ms=900,
)


def test_a_proposal_below_the_cut_line_is_rejected_in_the_judges_own_words(
    seeded, bookkeeping, tmp_path
):
    # A rejection with no reason cannot be learned from, and the words have to
    # be the judge's own rather than a line Fynd wrote about the score.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=HarshJudge()
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["proposals"] == 1
    assert summary.step_counts["rejected"] == 1
    assert seeded.execute(
        "SELECT status, judge_score, judge_reason, reject_reason "
        "FROM proposals WHERE id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == (
        "rejected",
        LOWEST_SCORE_KEPT - 1,
        None,
        HarshJudge.REASON,
    )
    # The paper still gave a sentence a proposal cites, so a later run leaves
    # it alone whichever pile the proposal landed in.
    assert seeded.execute(
        "SELECT outcome FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == ("used",)


def test_a_rejected_proposal_does_not_count_towards_the_run_goal(
    seeded, bookkeeping, tmp_path
):
    # The goal stop asks whether the run has what it came for, and a rejected
    # proposal is not that. Counting it would end a run of four rejections
    # with nothing to read and no papers left tried.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(10),
        models=HarshJudge(),
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["rejected"] == summary.step_counts["proposals"]
    assert summary.step_counts["proposals"] > PROPOSAL_LIMIT


def test_a_proposal_the_judge_would_not_score_is_kept_and_queued(
    seeded, bookkeeping, tmp_path
):
    # The writer call before the judge is the expensive one, at a measured
    # $0.0766 a proposal, so throwing the row away because the cheap step
    # would not answer would lose work already paid for. (21 December)
    judge = SilentJudge()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=judge
    )

    summary = discover("test-domain", adapters)

    assert summary.status == "finished"
    assert judge.tries == JUDGE_TRIES
    assert summary.step_counts["unscored"] == 1
    assert summary.step_counts["proposals"] == 1
    assert seeded.execute(
        "SELECT status, judge_score, judge_reason, reject_reason "
        "FROM proposals WHERE id = %s",
        (summary.proposal_ids[0],),
    ).fetchone() == ("queued", None, None, None)

    # Every try was paid for, so every try has its own row. One row for three
    # calls would leave the monthly cap of issue 4 short.
    assert bookkeeping.execute(
        "SELECT count(*), sum(cost_gbp) FROM model_calls "
        "WHERE discovery_run_id = %s AND step = 'judge'",
        (summary.run_id,),
    ).fetchone() == (JUDGE_TRIES, PAID.cost_gbp * JUDGE_TRIES)

    # The step says what happened, so the replay of issue 27 shows a judge
    # that would not answer rather than a step that never ran.
    assert bookkeeping.execute(
        "SELECT outcome FROM run_steps WHERE discovery_run_id = %s "
        "AND step = 'judge'",
        (summary.run_id,),
    ).fetchone() == ("no_score",)


def test_the_queue_carries_the_evidence_a_person_grades_on(
    seeded, bookkeeping, tmp_path
):
    # The judge exam of issue 16 needs twenty proposals with the owner's
    # verdict beside each one, and a verdict on the writing alone is the same
    # mistake the judge itself is warned against. So the quote, the paper and
    # the score ride with every row the page reads.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]

    # This run's proposal out of the whole queue, because the queue is every
    # queued idea in the database and real runs put real ones in it.
    # (21 December)
    queue = [one for one in read_queue(seeded) if one["id"] == proposal_id]

    assert len(queue) == 1
    graded = queue[0]
    assert graded["judge_score"] == "8"
    assert graded["judge_reason"].startswith("the quote states the gap")
    assert [quote["sentence"] for quote in graded["quotes"]] == [stubs.GAP_SENTENCE]
    assert graded["quotes"][0]["paper_title"] == stubs.PAPER_TITLE
    assert graded["quotes"][0]["paper_url"].startswith("https://")


def test_a_rejected_proposal_is_not_in_the_queue(seeded, bookkeeping, tmp_path):
    # The queue is the pile a person reads, and a rejection is the pile nobody
    # reads. A rejected proposal appearing here would be graded as if the
    # judge had kept it.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=HarshJudge()
    )

    summary = discover("test-domain", adapters)

    assert [
        one["id"] for one in read_queue(seeded) if one["id"] in summary.proposal_ids
    ] == []


def test_a_reused_quote_still_meets_the_months_cap_before_the_writer(
    seeded, bookkeeping, tmp_path
):
    # The cap check at the gap step guards only the path that reads the
    # paper. A run reusing quotes an earlier run stored skips that step, and
    # before 21 December it reached the writer and the judge, the two
    # expensive calls, with nobody asking what the month had spent.
    paper_id = "paper-with-quotes-and-no-money"
    seeded.execute(
        "INSERT INTO papers (id, source_id, title, authors, year, url, outcome) "
        "VALUES (%s, 'stub-paper-1', %s, ARRAY['Ada Lovelace'], 2026, "
        "'https://example.org/p', 'quoted')",
        (paper_id, stubs.PAPER_TITLE),
    )
    earlier_run = start_run(bookkeeping, "test-domain")
    seeded.execute(
        "INSERT INTO quotes (id, paper_id, sentence, discovery_run_id) "
        "VALUES ('reused-quote', %s, %s, %s)",
        (paper_id, stubs.GAP_SENTENCE, earlier_run),
    )
    # The month is already over the cap, on a call an earlier run paid for.
    record_cost(
        bookkeeping,
        earlier_run,
        "write_proposal",
        ModelCost(
            model="claude-opus-5",
            tokens_in=1,
            tokens_out=1,
            cost_gbp=monthly_cap_gbp(),
            duration_ms=1,
        ),
    )
    counting = CountingModels()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=counting
    )

    summary = discover("test-domain", adapters)

    assert summary.step_counts["capped_by_money"] == 1
    assert summary.step_counts["proposals"] == 0
    assert counting.gap_calls == 0


def test_a_real_run_has_no_stub_on_the_path_it_takes(tmp_path):
    # The failure this catches is a bundle that looks real and quietly asks
    # a stub for its papers, which would fill the catalog with the one
    # invented crop disease paper and nobody would see it until the page was
    # already live.
    bundle = for_discovery(None, None, tmp_path, model_api_key="not-a-real-key")

    assert isinstance(bundle.papers, ArxivPaperSearch)
    assert isinstance(bundle.links, HttpLinkCheck)
    assert isinstance(bundle.models, AnthropicModels)
    assert bundle.full_text.__class__.__name__ == "FirstRouteThatReads"

    # The two a discovery run never touches, each naming the ticket that
    # builds it. Nothing found is the truth today, and the writer is told so
    # in a sentence rather than handed an empty space.
    assert bundle.solutions.search(GAP_FOR_THE_BUNDLE) == []
    with pytest.raises(NotImplementedError):
        bundle.host.publish(None)


GAP_FOR_THE_BUNDLE = Gap(sentence=stubs.GAP_SENTENCE, paper_section="5 Conclusion")


# The five sentences of one paper, which is the shape of arXiv 2601.02065:
# its limitations section lists five limitations in five subsections, and on
# 25 December all four ideas of one run came from that single paper. The
# sentences have to appear in the paper's own words, because check 4 drops a
# sentence the paper does not hold. (issue 54)
FIVE_GAPS = tuple(
    f"The system cannot answer question {number} of the five we left open."
    for number in range(1, 6)
)


class WordyPaper:
    """A full text that holds five gap sentences instead of one."""

    def fetch(self, paper):
        return stubs.FullTextResult(
            sections=(
                stubs.Section(heading=None, text=stubs.PAPER_TITLE),
                stubs.Section(heading="6 Limitations", text=" ".join(FIVE_GAPS)),
            ),
            route="stub",
            source_url=paper.url,
        )


class FiveGapsEachTime(stubs.StubModels):
    """A gap finder that returns all five sentences of the paper it reads."""

    def find_gap_sentences(self, paper):
        return list(FIVE_GAPS), stubs.FREE


def test_one_paper_gives_one_idea_to_a_run(seeded, bookkeeping, tmp_path):
    # The run of 25 December read one paper, found five gap sentences in it,
    # and wrote four ideas off that one paper, because the only stop counted
    # ideas and nothing counted papers.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(10),
        full_text=WordyPaper(),
        models=FiveGapsEachTime(),
    )

    summary = discover("test-domain", adapters)

    papers_behind_the_ideas = seeded.execute(
        """
        SELECT count(DISTINCT quotes.paper_id)
        FROM proposals
        JOIN proposal_quotes ON proposal_quotes.proposal_id = proposals.id
        JOIN quotes ON quotes.id = proposal_quotes.quote_id
        WHERE proposals.discovery_run_id = %s
        """,
        (summary.run_id,),
    ).fetchone()[0]
    assert len(summary.proposal_ids) == PROPOSAL_LIMIT
    assert papers_behind_the_ideas == PROPOSAL_LIMIT
    assert summary.step_counts["papers_with_ideas"] == PROPOSAL_LIMIT


def test_a_papers_other_sentences_wait_for_a_later_run(seeded, bookkeeping, tmp_path):
    # The four sentences the run did not use are paid for and stored, so the
    # paper stays open and the next run writes them before it pays to read
    # anything new.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(10),
        full_text=WordyPaper(),
        models=FiveGapsEachTime(),
    )

    summary = discover("test-domain", adapters)

    first_paper = seeded.execute(
        "SELECT id, outcome FROM papers WHERE source_id = 'many-paper-0'"
    ).fetchone()
    unused = seeded.execute(
        """
        SELECT count(*) FROM quotes
        LEFT JOIN proposal_quotes ON proposal_quotes.quote_id = quotes.id
        WHERE quotes.paper_id = %s AND proposal_quotes.quote_id IS NULL
        """,
        (first_paper[0],),
    ).fetchone()[0]
    assert unused == len(FIVE_GAPS) - 1
    # 'quoted' is the open outcome of migration 006: the paper gave
    # sentences and they are not all spent. 'used' is settled, and writing it
    # here would shut the paper for good with four paid-for sentences inside
    # it that nobody has read.
    assert first_paper[1] == "quoted"
    assert first_paper[1] not in SETTLED_OUTCOMES
    assert summary.status == "finished"


def test_a_run_with_one_readable_paper_ends_with_one_idea(
    seeded, bookkeeping, tmp_path
):
    # A thin domain, where one paper is all there is. One idea is the right
    # answer, and four off that paper is the bug.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(1),
        full_text=WordyPaper(),
        models=FiveGapsEachTime(),
    )

    summary = discover("test-domain", adapters)

    assert len(summary.proposal_ids) == 1
    assert summary.step_counts["papers_with_ideas"] == 1


class PapersOnce:
    """A search that finds papers the first time and nothing after that."""

    def __init__(self, count: int):
        self.count = count
        self.times_asked = 0

    def search(self, query, since_year):
        self.times_asked += 1
        if self.times_asked > 1:
            return []
        return [
            dataclasses.replace(
                stubs.StubPaperSearch().search(query, since_year)[0],
                source_id=f"many-paper-{number}",
            )
            for number in range(self.count)
        ]


class CountingFullText(stubs.StubFullText):
    """The wordy paper, counting the fetches a second run must not make."""

    def __init__(self):
        self.fetches = 0

    def fetch(self, paper):
        self.fetches += 1
        return WordyPaper().fetch(paper)


def test_a_later_run_writes_the_sentences_already_paid_for(
    seeded, bookkeeping, tmp_path
):
    # The sentences cost a paid call and they are stored. A second run that
    # searched again and found nothing new would otherwise end empty while
    # four usable sentences sat in the database.
    full_text = CountingFullText()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=PapersOnce(2),
        full_text=full_text,
        models=FiveGapsEachTime(),
    )

    first = discover("test-domain", adapters)
    fetches_after_the_first_run = full_text.fetches
    second = discover("test-domain", adapters)

    # Two papers, one idea each, so the first run came up short of four.
    assert len(first.proposal_ids) == 2
    # The second run found no new paper and still wrote ideas, from the
    # sentences the first run stored.
    assert len(second.proposal_ids) == 2
    assert second.step_counts["papers_with_ideas"] == 2
    # And it paid nothing to read a paper again.
    assert full_text.fetches == fetches_after_the_first_run


def test_a_sentence_quoted_in_one_field_is_not_an_idea_in_another(
    seeded, bookkeeping, tmp_path
):
    # One paper can be found by two fields, and an idea takes the field of
    # the run that writes it. Without the field on the quote, the four
    # sentences this run stored would become ideas in somebody else's field.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(1),
        full_text=WordyPaper(),
        models=FiveGapsEachTime(),
    )
    discover("test-domain", adapters)
    paper_id = seeded.execute(
        "SELECT id FROM papers WHERE source_id = 'many-paper-0'"
    ).fetchone()[0]

    assert len(stored_gaps(seeded, paper_id, "test-domain")) == len(FIVE_GAPS) - 1
    assert stored_gaps(seeded, paper_id, "a-field-nobody-ran") == []
    assert papers_with_stored_gaps(seeded, "a-field-nobody-ran") == []


class NotAboutTheField(stubs.StubModels):
    """The stub models, except that the screen says no to every paper.

    It counts the calls, because a stored answer must never be paid for twice.
    """

    def __init__(self):
        self.screen_calls = 0

    def is_about_field(self, paper, field, meaning):
        self.screen_calls += 1
        return (
            FieldVerdict(
                is_about=False,
                reason="the paper is about question answering and names the "
                "field once as a possible application",
            ),
            stubs.FREE,
        )


class UnreachableScreen(stubs.StubModels):
    """The stub models, except that nothing answers the field question.

    ModelUnreachable and not urllib.error.URLError, because the provider's own
    connection and timeout errors are httpx errors and URLError never catches
    them. A test that raised URLError here would pass while a real network
    blip failed the whole run. (29 December)
    """

    def is_about_field(self, paper, field, meaning):
        raise ModelUnreachable("the screen could not be reached")


class CountingScreen(FiveGapsEachTime):
    """A gap finder that also counts how often the field screen was asked."""

    def __init__(self):
        self.screen_calls = 0

    def is_about_field(self, paper, field, meaning):
        self.screen_calls += 1
        return super().is_about_field(paper, field, meaning)


RELEVANCE = """
SELECT problem_domain, meaning_version, is_about, reason, prompt_version
FROM paper_field_relevance ORDER BY problem_domain, meaning_version
"""


def test_a_paper_about_something_else_gives_the_run_no_idea(
    seeded, bookkeeping, tmp_path
):
    # The bug of 26 December: eight of eighteen published ideas sat in a field
    # their paper never mentions, because nothing ever asked.
    models = NotAboutTheField()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=models
    )

    summary = discover("test-domain", adapters)

    assert summary.proposal_ids == []
    assert summary.step_counts["off_topic"] == 1
    assert summary.step_counts["papers"] == 1
    # The paper keeps 'pending' and not an outcome of its own. Off-topic is
    # per field, and the same paper may be about the next field that finds it.
    assert seeded.execute(
        "SELECT outcome FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == ("pending",)
    # The answer is stored with its reason, because an answer nobody can read
    # is not evidence.
    rows = seeded.execute(RELEVANCE).fetchall()
    assert len(rows) == 1
    problem_domain, version, is_about, reason, prompt_version = rows[0]
    assert (problem_domain, version, is_about) == ("test-domain", 1, False)
    assert reason != ""
    assert prompt_version == "stub"
    # The run's own story says why, so the replay of issue 27 shows the reason
    # and not only the verdict.
    outcome, detail = bookkeeping.execute(
        "SELECT outcome, detail FROM run_steps WHERE discovery_run_id = %s "
        "AND step = 'check_field'",
        (summary.run_id,),
    ).fetchone()
    assert outcome == "off_topic"
    assert detail == {"reason": reason}


def test_a_stored_answer_is_reused_and_the_model_is_not_paid_twice(
    seeded, bookkeeping, tmp_path
):
    # The screen is a paid call on every paper of every run, so an answer that
    # was not reused would be bought again every morning.
    models = CountingScreen()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path),
        papers=ManyPapers(1),
        full_text=WordyPaper(),
        models=models,
    )

    first = discover("test-domain", adapters)
    second = discover("test-domain", adapters)

    # One paper, screened once, and the second run read the stored answer.
    assert models.screen_calls == 1
    assert len(first.proposal_ids) == 1
    assert len(second.proposal_ids) == 1
    assert bookkeeping.execute(
        "SELECT outcome FROM run_steps WHERE discovery_run_id = %s "
        "AND step = 'check_field'",
        (second.run_id,),
    ).fetchone() == ("reused",)
    # One paid call for the screen across both runs, which is what the money
    # record has to show.
    assert bookkeeping.execute(
        "SELECT count(*) FROM model_calls WHERE discovery_run_id = ANY(%s) "
        "AND step = 'check_field'",
        ([first.run_id, second.run_id],),
    ).fetchone() == (1,)


def test_a_reworded_field_sentence_makes_the_stored_answer_stale(
    seeded, bookkeeping, tmp_path
):
    # The answer was given against one wording. A reworded sentence is a
    # different question, so reusing the old answer would be answering a
    # question nobody asked.
    models = NotAboutTheField()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=models
    )

    discover("test-domain", adapters)
    bookkeeping.execute(
        "INSERT INTO field_meanings (problem_domain, version, meaning) "
        "VALUES ('test-domain', 2, %s)",
        ("the growing of food in the real world, and keeping livestock",),
    )
    discover("test-domain", adapters)

    assert models.screen_calls == 2
    # Both answers are kept, under the wording each one was given against.
    assert [
        (version, is_about)
        for _, version, is_about, _, _ in seeded.execute(RELEVANCE).fetchall()
    ] == [(1, False), (2, False)]


def test_the_same_paper_is_screened_again_for_another_field(
    second_field, seeded, bookkeeping, tmp_path
):
    # A no for energy says nothing about healthcare, so an answer is reused
    # for one field and never for another.
    models = NotAboutTheField()
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=models
    )

    discover("test-domain", adapters)
    discover(second_field, adapters)

    assert models.screen_calls == 2
    assert [
        problem_domain
        for problem_domain, _, _, _, _ in seeded.execute(RELEVANCE).fetchall()
    ] == [second_field, "test-domain"]


def test_a_screen_nobody_answered_is_never_read_as_a_pass(
    seeded, bookkeeping, tmp_path
):
    # The same split the fetch step makes: a service that did not answer says
    # nothing about the paper, and a paper that walked past an unanswered
    # screen is exactly the paper this check exists to stop.
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=UnreachableScreen()
    )

    summary = discover("test-domain", adapters)

    assert summary.proposal_ids == []
    assert summary.step_counts["unscreened"] == 1
    assert summary.step_counts["off_topic"] == 0
    # Pending, so the next run asks again, and nothing was stored.
    assert seeded.execute(
        "SELECT outcome FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == ("pending",)
    assert seeded.execute(RELEVANCE).fetchall() == []
    assert bookkeeping.execute(
        "SELECT outcome FROM run_steps WHERE discovery_run_id = %s "
        "AND step = 'check_field'",
        (summary.run_id,),
    ).fetchone() == ("unscreened",)


def test_a_paper_keeps_the_abstract_the_search_sent(seeded, bookkeeping, tmp_path):
    # Until migration 009 the abstract arrived in the search answer and was
    # thrown away, so the screen had nothing but a title to read.
    discover("test-domain", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert seeded.execute(
        "SELECT abstract FROM papers WHERE source_id = 'stub-paper-1'"
    ).fetchone() == (stubs.PAPER_ABSTRACT,)
