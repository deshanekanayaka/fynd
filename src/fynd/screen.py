"""Whether a paper is about the field the run is searching: the sentence that
says what the field means, and the answer stored against one paper, one field
and one version of that sentence.

No model is called here. The call lives behind the Models seam like every other
paid call, and this module holds only the decision of which wording to ask with
and where the answer goes, so that an answer is reused for an exact match and
for nothing else. (27 December)
"""

import psycopg

from fynd.adapters import FieldVerdict


class FieldMeaningMissing(Exception):
    """Raised when a run must not start, because its field has no sentence."""


def newest_meaning(
    connection: psycopg.Connection, problem_domain: str
) -> tuple[int, str] | None:
    """Read the newest sentence saying what one field means.

    The newest version and not every version, because that is the wording a run
    asks with. The older ones stay in the table so the answers given against
    them can still be read back.

    Args:
        connection: The connection to ask.
        problem_domain: The field to read the sentence for.

    Returns:
        The version and the sentence, or None when the field has none.
    """
    row = connection.execute(
        "SELECT version, meaning FROM field_meanings WHERE problem_domain = %s "
        "ORDER BY version DESC LIMIT 1",
        (problem_domain,),
    ).fetchone()
    if row is None:
        return None
    version, meaning = row
    return version, meaning


def stored_answer(
    connection: psycopg.Connection,
    paper_id: str,
    problem_domain: str,
    meaning_version: int,
    prompt_version: str,
) -> FieldVerdict | None:
    """Read the answer an earlier run already paid for, if there is one.

    Four things are matched exactly. A no for energy says nothing about
    healthcare, an answer given against an older wording of the field is an
    answer to a different question, and an answer given by an older prompt is
    an answer nobody is asking for any more. None of the three is reused.

    The prompt is matched here and is not part of the key, which is the one
    place the two differ: a new prompt writes over the old answer rather than
    standing beside it. Keeping both would let the exam of issue 66 score two
    wordings on one paper, and that is a change to the key and to the
    27 December entry, so it waits for the owner. (29 December)

    Args:
        connection: The connection the work rides on.
        paper_id: The paper the question is about.
        problem_domain: The field the question is about.
        meaning_version: The version of that field's sentence.
        prompt_version: The name of the prompt the answer must have come from.

    Returns:
        The stored answer and its reason, or None when nothing was asked yet.
    """
    row = connection.execute(
        "SELECT is_about, reason FROM paper_field_relevance "
        "WHERE paper_id = %s AND problem_domain = %s AND meaning_version = %s "
        "AND prompt_version = %s",
        (paper_id, problem_domain, meaning_version, prompt_version),
    ).fetchone()
    if row is None:
        return None
    is_about, reason = row
    return FieldVerdict(is_about=is_about, reason=reason)


def record_answer(
    connection: psycopg.Connection,
    paper_id: str,
    problem_domain: str,
    meaning_version: int,
    verdict: FieldVerdict,
    model: str,
    prompt_version: str,
) -> None:
    """Store one answer, so no later run pays to ask the same question again.

    It writes over the answer already there, where there is one. Two cases
    reach that. A new prompt version, which stored_answer above would not
    reuse, so the old answer is dead weight. And two runs of the same field
    overlapping, where the second would otherwise wait on the first run's lock
    and then die of a key it cannot have. (29 December)

    Args:
        connection: The connection the work rides on. The answer is work and
            not bookkeeping: a run whose rows are thrown away must not leave
            an answer behind that nothing in the record stands behind.
        paper_id: The paper the question was about.
        problem_domain: The field the question was about.
        meaning_version: The version of that field's sentence it was asked
            with.
        verdict: What the model said, and why.
        model: The model that answered, as the answer named it.
        prompt_version: The name of the prompt it was asked with.
    """
    with connection.transaction():
        connection.execute(
            """
            INSERT INTO paper_field_relevance (
                paper_id, problem_domain, meaning_version, is_about, reason,
                model, prompt_version
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (paper_id, problem_domain, meaning_version)
            DO UPDATE SET
                is_about = EXCLUDED.is_about,
                reason = EXCLUDED.reason,
                model = EXCLUDED.model,
                prompt_version = EXCLUDED.prompt_version,
                answered_at = now()
            """,
            (
                paper_id,
                problem_domain,
                meaning_version,
                verdict.is_about,
                verdict.reason,
                model,
                prompt_version,
            ),
        )


def refuse_without_field_meaning(
    bookkeeping: psycopg.Connection, problem_domain: str
) -> None:
    """Stop the run if the field it searches has no sentence saying what it is.

    One query, run once before the first paid call, beside the research domain
    check it copies. The alternative is a run that screens every paper against
    an empty sentence, which is a model asked what "energy" means with nothing
    to go on.

    Args:
        bookkeeping: The connection to ask. The committed rows are what
            matters, which is what this connection reads.
        problem_domain: The field this run searches in.

    Raises:
        FieldMeaningMissing: If that field has no sentence, naming the command
            that writes them.
    """
    if newest_meaning(bookkeeping, problem_domain) is None:
        raise FieldMeaningMissing(
            f"The field {problem_domain!r} has no sentence saying what it "
            "means, so no paper can be checked against it. Run `fynd seed` "
            "first."
        )
