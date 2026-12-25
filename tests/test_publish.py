"""The eight promises the publish seam keeps.

A proposal whose quotes carry a plain summary goes live and the host wrote its
three pages. A proposal whose cited quote has none is refused, nothing is
written, and it stays queued. A rejected proposal is refused the same way, and
so is one the judge gave no score to. The defects these catch are pages built
before the database write, a refusal leaking a half published row, a refusal
arriving as a database error, and an unscored proposal reaching a reader with
nothing behind it.

The last four are about the JSON file the pages are built from. It holds
every published idea with its evidence, it leaves out everything still queued,
it leaves out a field Fynd cannot prove rather than writing it empty, and the
host the owner publishes through writes that one file and nothing else.

Every test builds its proposal with the discovery stubs, because that is the
only way a proposal row exists, and it keeps the setup to one call.
"""

import dataclasses
import json

import pytest

from fynd import stubs
from fynd.pipeline import discover
from fynd.publish import (
    ExportFolderHost,
    PublishRefused,
    publish,
    read_site,
    write_export,
)

# status is a generated column. The database works out which pile a proposal
# is in from published_at and reject_reason, so reading both says whether
# the write happened and which pile it put the proposal in.
STATUS_AND_WHETHER_PUBLISHED = (
    "SELECT status, published_at IS NOT NULL FROM proposals WHERE id = %s"
)


# The suite runs against the same database the real catalog is published
# from, so the export it reads holds the published ideas of the project as
# well as the one the test made. Every assertion below therefore names its own
# idea rather than the whole file. Issue 56 gives the tests a database of
# their own. (25 December)
def idea_in(site: dict, proposal_id: str) -> dict | None:
    """Find one test's own idea in an export that holds the real ones too."""
    for idea in site["proposals"]:
        if idea["id"] == proposal_id:
            return idea
    return None


def test_a_summarized_proposal_goes_live_with_three_pages(
    seeded, bookkeeping, tmp_path
):
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]

    written = publish(proposal_id, adapters)

    pages = [path.relative_to(tmp_path).as_posix() for path in written]
    assert "index.html" in pages
    assert "domains/test-domain.html" in pages
    assert f"proposals/{proposal_id}.html" in pages
    assert seeded.execute(
        STATUS_AND_WHETHER_PUBLISHED, (proposal_id,)
    ).fetchone() == ("published", True)


def test_a_proposal_whose_quote_has_no_summary_is_refused(
    seeded, bookkeeping, tmp_path
):
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    summary = discover("test-domain", adapters)
    proposal_id = summary.proposal_ids[0]
    # Take the plain summary back off, which is the state a run that stopped
    # between step 3 and step 7 leaves behind.
    seeded.execute(
        "UPDATE quotes SET plain_summary = NULL WHERE discovery_run_id = %s",
        (summary.run_id,),
    )

    with pytest.raises(PublishRefused):
        publish(proposal_id, adapters)

    assert seeded.execute(
        STATUS_AND_WHETHER_PUBLISHED, (proposal_id,)
    ).fetchone() == ("queued", False)
    assert list(tmp_path.iterdir()) == []


def test_a_rejected_proposal_is_refused(seeded, bookkeeping, tmp_path):
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    seeded.execute(
        "UPDATE proposals SET reject_reason = 'weak' WHERE id = %s", (proposal_id,)
    )

    with pytest.raises(PublishRefused):
        publish(proposal_id, adapters)

    # The database would raise CheckViolation and leave the transaction
    # unusable, so this proves the refusal happened before the write.
    assert seeded.execute(
        "SELECT reject_reason FROM proposals WHERE id = %s", (proposal_id,)
    ).fetchone() == ("weak",)
    assert list(tmp_path.iterdir()) == []


def test_a_proposal_with_no_judge_score_is_refused(seeded, bookkeeping, tmp_path):
    # Migration 008 let the score box sit empty, so that a proposal the judge
    # would not score is kept rather than thrown away. The guard the column
    # used to hold lives here now, and without it an idea nothing scored
    # would reach a student.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    seeded.execute(
        "UPDATE proposals SET judge_score = NULL, judge_reason = NULL "
        "WHERE id = %s",
        (proposal_id,),
    )

    with pytest.raises(PublishRefused):
        publish(proposal_id, adapters)

    assert seeded.execute(
        STATUS_AND_WHETHER_PUBLISHED, (proposal_id,)
    ).fetchone() == ("queued", False)
    assert list(tmp_path.iterdir()) == []


def test_the_export_holds_every_published_idea_with_its_evidence(
    seeded, bookkeeping, tmp_path
):
    # The JSON file is the whole agreement between the pipeline and the pages.
    # Without this test a renamed field reaches the build as a missing box,
    # and the build is the first place anybody would see it.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    publish(proposal_id, adapters)

    path = write_export(read_site(seeded), tmp_path / "data" / "site.json")

    site = json.loads(path.read_text())
    assert "test-domain" in site["domains"]
    idea = idea_in(site, proposal_id)
    assert idea is not None
    assert idea["problem_domain"] == "test-domain"
    assert idea["research_domain"] == "computer vision"
    assert idea["published_at"].startswith("20")
    assert idea["quotes"][0]["sentence"] == stubs.GAP_SENTENCE
    assert idea["quotes"][0]["plain_summary"]
    assert idea["quotes"][0]["paper_title"] == stubs.PAPER_TITLE
    # The shelf alone cannot say what the paper is, so the code and arXiv's
    # own words for it ride with every idea whose paper carries a category.
    assert idea["arxiv_category"] == stubs.PAPER_CATEGORY
    assert idea["arxiv_category_name"] == "Computer Vision and Pattern Recognition"


def test_an_idea_whose_paper_has_no_category_exports_neither_arxiv_field(
    seeded, bookkeeping, tmp_path
):
    # A source outside arXiv publishes no taxonomy, and the page must then
    # print the shelf alone. An empty string or a null would reach the shape
    # check as a field of the wrong type and stop the build.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    publish(proposal_id, adapters)
    seeded.execute(
        "UPDATE papers SET category = NULL WHERE id IN ("
        "SELECT q.paper_id FROM proposal_quotes pq "
        "JOIN quotes q ON q.id = pq.quote_id WHERE pq.proposal_id = %s)",
        (proposal_id,),
    )

    path = write_export(read_site(seeded), tmp_path / "data" / "site.json")

    idea = idea_in(json.loads(path.read_text()), proposal_id)
    assert idea is not None
    assert "arxiv_category" not in idea
    assert "arxiv_category_name" not in idea
    assert idea["research_domain"] == "computer vision"


def test_the_export_leaves_out_an_idea_nobody_published(
    seeded, bookkeeping, tmp_path
):
    # A queued idea on the site would show a student an idea that no score and
    # no link check ever stood behind.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    queued_id = discover("test-domain", adapters).proposal_ids[0]

    path = write_export(read_site(seeded), tmp_path / "site.json")

    site = json.loads(path.read_text())
    assert idea_in(site, queued_id) is None
    assert "test-domain" not in site["domains"]


def test_publishing_through_the_export_host_writes_the_file_the_pages_read(
    seeded, bookkeeping, tmp_path
):
    # The host a run carries refuses to publish, so for a long time nothing
    # could put an idea live without writing Python by hand.
    adapters = stubs.adapters(seeded, bookkeeping, tmp_path)
    proposal_id = discover("test-domain", adapters).proposal_ids[0]
    path = tmp_path / "data" / "site.json"

    written = publish(
        proposal_id, dataclasses.replace(adapters, host=ExportFolderHost(path))
    )

    assert written == [path]
    assert idea_in(json.loads(path.read_text()), proposal_id) is not None
