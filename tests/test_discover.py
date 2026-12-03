"""The two promises the discovery seam keeps.

A run with the stubs stores one paper, one quote and one proposal, and the run
row holds both a start time and a finish time. A run that dies keeps its
record and nothing else. The defects these catch are a step that stops writing
its row, and a failure record written where the rollback takes it away.
"""

import dataclasses

import pytest

from fynd import stubs
from fynd.pipeline import discover

ROWS = """
SELECT
  (SELECT count(*) FROM papers WHERE source_id = 'stub-paper-1'),
  (SELECT count(*) FROM quotes WHERE discovery_run_id = %(run)s),
  (SELECT count(*) FROM proposals WHERE discovery_run_id = %(run)s)
"""


def test_a_stub_run_stores_one_paper_one_quote_and_one_proposal(
    seeded, bookkeeping, tmp_path
):
    summary = discover("agriculture", stubs.adapters(seeded, bookkeeping, tmp_path))

    assert summary.status == "finished"
    assert summary.step_counts == {
        "papers": 1,
        "skipped": 0,
        "quotes": 1,
        "proposals": 1,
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


class FallingOverModels(stubs.StubModels):
    """The stub models, except that the last paid step dies."""

    def judge(self, draft):
        raise RuntimeError("the judge fell over")


def test_a_failed_run_keeps_its_record_and_nothing_else(seeded, bookkeeping, tmp_path):
    adapters = dataclasses.replace(
        stubs.adapters(seeded, bookkeeping, tmp_path), models=FallingOverModels()
    )

    with pytest.raises(RuntimeError):
        discover("agriculture", adapters)

    # Read through the other connection, which cannot see a row the work
    # transaction has not committed. Whatever it can see was committed on its
    # own, which is the promise.
    run_id, status, failure_reason, step_counts = bookkeeping.execute(
        "SELECT id, status, failure_reason, step_counts FROM discovery_runs "
        "WHERE problem_domain = 'agriculture'"
    ).fetchone()
    assert status == "failed"
    assert failure_reason == "the judge fell over"
    # The counts say how far the run got, so the next morning the record alone
    # answers the question.
    assert step_counts == {"papers": 1, "skipped": 0, "quotes": 1, "proposals": 0}

    # And nothing else. The work is thrown away, because half an idea in the
    # database is worse than no idea.
    assert bookkeeping.execute(
        "SELECT count(*) FROM quotes WHERE discovery_run_id = %s", (run_id,)
    ).fetchone() == (0,)
