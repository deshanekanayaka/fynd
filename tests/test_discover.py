"""The promise the discovery seam keeps.

A run with the stubs stores one paper, one quote and one proposal, and the run
row holds both a start time and a finish time. The defect this catches is any
step that stops writing its row.
"""

from fynd import stubs
from fynd.pipeline import discover

ROWS = """
SELECT
  (SELECT count(*) FROM papers WHERE source_id = 'stub-paper-1'),
  (SELECT count(*) FROM quotes WHERE discovery_run_id = %(run)s),
  (SELECT count(*) FROM proposals WHERE discovery_run_id = %(run)s)
"""


def test_a_stub_run_stores_one_paper_one_quote_and_one_proposal(seeded, tmp_path):
    summary = discover("agriculture", stubs.adapters(seeded, tmp_path))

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
