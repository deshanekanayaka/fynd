# How Fynd's code is written

These rules were read out of the code, not decided in advance. Every one of them names the file that
proves it. Follow them so that a file written today reads like the file beside it.

This is about style and shape. The method for deciding what to build is in
[system-design/how-to-design-a-ticket.md](./system-design/how-to-design-a-ticket.md).

## The file

Open every module with a docstring that says what the file is for, and then the one rule that
governs it. `arxiv.py` says it asks arXiv, and then that no second service is asked whether a paper
is open access. `seed.py` says it holds data and not schema, which is why it is a command and not a
migration.

Put the constants at the top, each with the reason beside it. A reason is a sentence, and a number
in it is measured. `PAGE_SIZE = 25` in `arxiv.py` carries the arithmetic that produced 25.

## The names

Name a thing after its job, not after the field it belongs to. `REFERENCE_MARKERS_TO_REMOVE` says
the job. `CITATION` named the thing a marker points at, and it was renamed on 11 December.

Say which limit a limit is. `LEAST_CHARACTERS` in `fulltext.py` is a floor and
`MOST_ANSWER_TOKENS` in `models.py` is a ceiling, and neither needs its comment read first.

Use the project's own words, which are in [CONTEXT.md](./CONTEXT.md). A word the documents never use
is a word a reader has to learn. "Typeset" left `quotes.py` for that reason, because this project
says punctuation.

Write names out in full. `position_in`, `heading_and_words` and `read_patiently` are the house
length. No abbreviation is short enough to be worth a second reading.

## The comments

Say why, never what. The reader can see what the line does.

Keep a comment block to four lines. Comment lines run about a tenth of the file, which is what
`fulltext.py` and `arxiv.py` both measure.

Carry the date or the number that settled the choice. `fulltext.py` says "Measured on 7 December,
that route read 23 of 30 agriculture papers". `models.py` ends a comment with "(10 December)", which
is the entry in [system-design/decisions.md](./system-design/decisions.md) that holds the argument.

Give every function a docstring with Args, Returns and Raises. If the reason for the function is not
obvious from its name, put a short paragraph above Args. `publish.refuse_without_summary` is the
shape to copy.

## The errors

When the fault is Fynd's own, raise. `models.cost_of` raises `KeyError` for a model with no price,
because a call with no price spends money the monthly cap cannot see.

When the failure is a fact about the world, return `None` or an empty result. A paper no route can
read is `unreadable` and keeps a date for the next free try. A server that timed out is
`unreachable`, so the paper stays `pending` and the next run starts it again.

Name the exception after the decision it carries. `PublishRefused` and `TruncatedAnswer` both say
what happened and what follows.

## The seams

A seam is the line where Fynd's code stops and an outside service starts. Put every one of the five
behind a Protocol in `adapters.py`, and give each one a stub in `stubs.py`.

Let a test hand in its own reader, client or clock. `ArxivPaperSearch` takes `read_url` and
`AnthropicModels` takes `client`, so the whole suite runs with no network and spends nothing.

Give each table one writer. An adapter reports what a call cost and the pipeline writes the
`model_calls` row, because two writers for one table is two places to fix.

## The data

Make a record a frozen dataclass. Work a second view out of the first one rather than storing both.
`FullTextResult` holds the sections and works out `text` from them, so no route can fill one and
leave the other empty.

Where the type can hold the guard, put it there. `CitedQuote.plain_summary` is a plain string,
so a site export with an unsummarized quote cannot be built. Where the column has to accept null,
put the guard at the publish step instead.

## The tests

Write the test name as the promise, in a full sentence.
`test_a_reworded_sentence_is_dropped_and_counted` is the house style, and so is
`test_a_paper_nobody_could_read_says_so_and_waits`.

Name the real failure inside the test. A one-line comment says which measured problem the test
catches, so a later reader knows what breaks if the test goes.

Use real values from this project. A real arXiv id, a real gap sentence and a real domain name
belong in a test. A supermarket and a photographer do not.

## The migrations

Every statement is conditional, so that running the file twice changes nothing. `ADD COLUMN IF NOT
EXISTS` is the usual form, and a constraint sits in a `DO` block that asks the catalog first.

Give every column the reason it exists. Say which case leaves it empty. Migration 005 is longer
than its SQL, and that is correct, because the reason is the part nobody can recover later.

## Two standing rules

No model ever parses a document. Parsing is free and a model is not.

No code reads English to find out what a model said. Every answer arrives in a fixed shape, and a
shape is all it guarantees, which is why `fynd.quotes` still checks the words against the paper.
