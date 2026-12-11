"""The gate that keeps an invented sentence off a public page.

Every case here comes from the measurement of 3 December, which ran four real
papers through a cheap model and compared what came back against the papers
themselves. The sentences that look wrong in these tests are the sentences that
were really wrong, and the rest are real quotes a strict search rejected.
"""

from fynd.quotes import join_sections, position_in, section_at, to_one_spelling

# One paragraph as the extracted text holds it: curly marks, a stray space in
# front of a comma, and reference markers the author wrote.
PAPER = to_one_spelling(
    "3 Related work\n"
    "Early detectors reached 94% on clean images [12] . Finally , issues of "
    "lighting remain.\n"
    "5 Conclusion\n"
    "Generalisation to unseen field conditions [29] remains unexplored — "
    "we leave it to “future work”."
)


def test_a_sentence_copied_exactly_is_found():
    assert position_in("Finally, issues of lighting remain.", PAPER) is not None


def test_the_position_points_at_the_sentence():
    at = position_in("Finally, issues of lighting remain.", PAPER)
    assert PAPER[at:].startswith("Finally, issues")


def test_a_reference_marker_the_model_left_out_still_matches():
    # The paper writes "conditions [29] remains" and a model quoting the
    # sentence writes "conditions remains", because a marker is not a word.
    assert position_in(
        "Generalisation to unseen field conditions remains unexplored", PAPER
    ) is not None


def test_plain_quotation_marks_match_curly_ones():
    assert position_in('we leave it to "future work".', PAPER) is not None


def test_a_plain_dash_matches_a_long_one():
    assert position_in("remains unexplored - we leave it", PAPER) is not None


def test_a_rewording_is_rejected():
    # Every word of this is in the paper and the sentence is not. This is the
    # one case out of 62 that still failed in the measurement, and it is the
    # reason the check exists.
    assert position_in(
        "Issues of lighting are still unresolved.", PAPER
    ) is None


def test_a_sentence_from_another_paper_is_rejected():
    assert position_in("We propose a new transformer architecture.", PAPER) is None


def test_surrounding_quotation_marks_are_not_part_of_the_sentence():
    # A model sometimes hands back its answer already in quotes.
    assert position_in('"Finally, issues of lighting remain."', PAPER) is not None


def test_one_spelling_changes_no_word():
    assert to_one_spelling("Finally , issues  of\nlighting [12] remain.") == (
        "Finally, issues of lighting remain."
    )


def test_a_number_that_is_not_a_reference_is_left_alone():
    # "94%" and "[12]" sit next to each other in the paper, and only one of
    # them is a marker. A check that ate the percentage would be lying.
    assert "94%" in to_one_spelling("reached 94% on clean images [12] .")


# The four sections of one real paper, in the order arXiv serves them.
SECTIONS = (
    ("Abstract", "We test a detector outside its training region."),
    ("1 Introduction", "Yield loss is large in three regions."),
    ("4 Results", "Table 3 reports 94% on clean images [12] ."),
    ("5 Conclusion", "Generalisation to unseen field conditions [29] remains unexplored."),
)


def test_the_whole_paper_is_one_string():
    paper, _ = join_sections(SECTIONS)
    # The heading is in the string too, because the author wrote it and a
    # reader searching the paper finds it.
    assert "training region. 1 Introduction Yield loss" in paper


def test_a_sentence_is_found_wherever_it_sits():
    paper, _ = join_sections(SECTIONS)
    assert position_in("Table 3 reports 94% on clean images.", paper) is not None


def test_the_section_is_worked_out_from_the_position():
    paper, starts = join_sections(SECTIONS)
    at = position_in("Generalisation to unseen field conditions remains", paper)
    assert section_at(at, starts) == "5 Conclusion"


def test_the_first_section_owns_the_first_position():
    paper, starts = join_sections(SECTIONS)
    at = position_in("We test a detector", paper)
    assert section_at(at, starts) == "Abstract"


def test_a_paper_with_no_headings_names_no_section():
    # What a PDF gives: one section, no heading, the whole paper inside it.
    paper, starts = join_sections([(None, "Future work should test other regions.")])
    at = position_in("Future work should test other regions.", paper)
    assert section_at(at, starts) is None


def test_a_heading_with_no_body_names_only_itself():
    # A figure list whose contents were dropped leaves a bare heading. It must
    # not swallow the section that follows it.
    paper, starts = join_sections(
        [("Abstract", "One sentence."), ("Figures", "   "), ("1 Introduction", "Two.")]
    )
    assert paper == "Abstract One sentence. Figures 1 Introduction Two."
    assert section_at(position_in("Two.", paper), starts) == "1 Introduction"


def test_a_section_with_nothing_in_it_takes_no_place():
    paper, starts = join_sections([("Abstract", "One sentence."), (None, "  ")])
    assert paper == "Abstract One sentence."
    assert [name for _, name in starts] == ["Abstract"]


def test_curly_quotation_marks_around_the_answer_are_taken_off():
    # A model hands its answer back inside the paper's own marks as often as
    # inside plain ones. Both are the sentence and neither is a rewording.
    assert position_in(
        "“Finally, issues of lighting remain.”", PAPER
    ) is not None


def test_a_sentence_with_no_words_in_it_is_not_in_the_paper():
    # The empty string sits inside every string, so a degenerate answer would
    # otherwise store a quote with no words at position zero.
    for nothing in ("", "   ", '""', "“”"):
        assert position_in(nothing, PAPER) is None


def test_a_sentence_the_paper_states_twice_answers_with_the_first():
    twice, starts = join_sections(
        [
            ("Abstract", "Field conditions remain unexplored."),
            ("5 Conclusion", "Field conditions remain unexplored."),
        ]
    )
    at = position_in("Field conditions remain unexplored.", twice)
    # Both places are real, and the first is the one a reader also lands on.
    assert section_at(at, starts) == "Abstract"
