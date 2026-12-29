"""The exam that scores each search query shape against the owner's labels.

The file it reads is eval/golden/field-screen-2026-12-29.json, which holds
the pooled papers the query shapes returned and one label per paper, written
by hand. The counting is proved here on a small exam this file writes itself, so a
label the owner changes in the real file cannot turn a test red.
"""

import json

import pytest

from fynd.cli import ConfigError, exam_report, screen_exam


# A small exam, in the shape of eval/golden/field-screen-2026-12-29.json. The
# real file holds the 37 pooled papers the owner labelled on 29 December, and
# the counting is proved here instead so that relabelling a paper there is not
# a test change.
EXAM = {
    "field": "energy",
    "field_meaning_version": 1,
    "papers_offered": 3,
    "queries": [
        {
            "name": "today-2",
            "shape": "as it is today",
            "text": "energy data question answering over documents",
        },
        {
            "name": "concept-1",
            "shape": "concept queries",
            "text": "electricity load forecasting limitations",
        },
    ],
    "candidates": [
        {
            "source_id": "2105.14013",
            "title": "Feature extraction and evaluation for BioMedical "
            "Question Answering",
            "abstract": "We answer four types of question on the BioASQ set.",
            "offered_by": ["today-2"],
            "label": "no",
        },
        {
            "source_id": "2110.13179",
            "title": "Probabilistic Hierarchical Forecasting with Deep "
            "Poisson Mixtures",
            "abstract": "We forecast electricity demand across a hierarchy.",
            "offered_by": ["concept-1"],
            "label": "yes",
        },
        {
            "source_id": "2108.12898",
            "title": "Generating Answer Candidates for Quizzes",
            "abstract": "We generate quiz questions from a passage of text.",
            "offered_by": ["today-2"],
            "label": "no",
        },
    ],
}


def test_each_query_shape_is_scored_on_both_kinds_of_error():
    # The second count is the one that decides it. A query cannot report a
    # paper it never returned, so the pool is what makes a missed paper
    # visible instead of invisible.
    report = exam_report(EXAM, {"2105.14013": True, "2110.13179": True})

    assert report["as it is today"] == {
        "queries": ["today-2"],
        "offered": 2,
        # The biomedical question answering paper of 26 December, which this
        # query offered and the screen let through.
        "passed": ["2105.14013"],
        # The forecasting paper, which this shape never offered at all.
        "never_offered": ["2110.13179"],
        # The quiz paper, which nothing has screened yet, so it is not
        # counted as one the screen caught.
        "unscreened": 1,
    }
    assert report["concept queries"] == {
        "queries": ["concept-1"],
        "offered": 1,
        "passed": [],
        "never_offered": [],
        "unscreened": 0,
    }


def test_a_part_labelled_exam_is_refused_and_the_file_is_named(tmp_path):
    # An exam of part of a pool is a guess: a paper with no label is counted
    # by neither number above, so leaving thirty six of thirty seven empty
    # would print the whole pool's size beside errors counted from one paper.
    path = tmp_path / "field-screen.json"
    part_labelled = dict(
        EXAM,
        candidates=[
            EXAM["candidates"][0],
            *[dict(candidate, label=None) for candidate in EXAM["candidates"][1:]],
        ],
    )
    path.write_text(json.dumps(part_labelled))

    with pytest.raises(ConfigError) as refusal:
        screen_exam(path)

    assert str(path) in str(refusal.value)
    assert "2 of 3" in str(refusal.value)


def test_an_exam_with_no_labels_is_refused_and_the_file_is_named(tmp_path):
    # An exam with no labels is a guess: nothing in it says which papers are
    # about the field, so neither count above means anything.
    path = tmp_path / "field-screen.json"
    unlabelled = dict(
        EXAM,
        candidates=[dict(candidate, label=None) for candidate in EXAM["candidates"]],
    )
    path.write_text(json.dumps(unlabelled))

    with pytest.raises(ConfigError) as refusal:
        screen_exam(path)

    assert str(path) in str(refusal.value)


def test_the_exam_scores_the_answers_the_file_carries(tmp_path, capsys):
    # The file is the frozen record of one measurement, so the command reads
    # the screen's own answers out of it and needs no database and no earlier
    # run. Without this the only prompt that could ever be scored would be the
    # one a run had already paid for. (29 December)
    path = tmp_path / "field-screen.json"
    answered = dict(
        EXAM,
        candidates=[
            dict(candidate, screen_said=candidate["label"] == "yes")
            for candidate in EXAM["candidates"]
        ],
    )
    path.write_text(json.dumps(answered))

    assert screen_exam(path) == 0

    printed = capsys.readouterr().out
    # Every answer agrees with the label here, so no shape let an off-topic
    # paper through, and the one energy paper was offered by one shape only.
    assert "off-topic papers that passed the screen: 0" in printed
    assert "papers labelled energy that it never offered: 1" in printed
