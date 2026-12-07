# The bug log

One entry per defect that reached a file that ships. Read one entry in under a minute, at two in
the morning, and understand it without opening another file.

Newest first. Five lines each, in this order.

1. **What broke.** One or two sentences, in words a stranger knows.
2. **How we saw it.** The message on the screen, or the thing that looked wrong.
3. **Why.** The logic that was wrong, stated as logic.
4. **Fix.** The new logic, then the file.
5. **Next time.** The rule as logic, then the test that holds it.

The title says the effect, not the internals. "Be careful" is never an answer on line five.

---

## 2026-12-07: A single refusal from arXiv wrote off twenty good papers

**What broke.** arXiv is allowed to refuse a request for reasons that have nothing to do with the
paper. Fynd read every refusal as "this paper has no free copy".

**How we saw it.** The review of issue 6 found it. One 403 answer inside a run of twenty papers
marks all twenty `unreadable` and hides them for ninety days.

**Why.** The code asked "was this answer a busy signal?" and treated every other answer as a
missing paper. The right question is narrower: only "no such page" and "gone for good", which are
404 and 410, say anything about the paper.

**Fix.** `src/fynd/fulltext.py` names those two answers. Every other refusal goes to the caller,
and the paper stays `pending` for a later run.

**Next time.** A service can refuse for its own reasons. Split "no such thing" from "not now"
before anything is written to the database. The test is
`test_a_refusal_is_never_mistaken_for_a_missing_paper`.

---

## 2026-12-07: A slow server threw away two finished proposals

**What broke.** One paper that never answered ended the run, and the proposals that run had
already written disappeared with it.

**How we saw it.** The same review found it. The run row says `failed`, and the two proposals are
not in the database.

**Why.** The code tried again after a server said "I am busy". A server that says nothing at all
raises a different kind of error, and the code only caught the first kind. The second kind
travelled all the way out of the run.

**Fix.** The retry in `src/fynd/fulltext.py` now covers silence as well as a busy answer. After
three tries it hands the error up, and `src/fynd/pipeline.py` leaves that one paper for later and
moves to the next.

**Next time.** "The server said no" and "the server said nothing" are two different events. Test
both for every outside service. The test is `test_a_timeout_is_tried_again_and_then_handed_on`.

---

## 2026-12-07: A picture in the reference list deleted the rest of the paper

**What broke.** Fynd read the start of a paper and silently dropped everything after its reference
list, including the appendix.

**How we saw it.** The review found it, with a page that repeats it. Nothing failed and nothing
was logged. The text was just short.

**Why.** To skip the reference list, the reader counts tags. It adds one for every tag that
opens, and takes one away for every tag that closes. When the count comes back down, the skip
ends. A picture tag opens and never closes, so the count never came back down.

**Fix.** `VOID_TAGS` in `src/fynd/fulltext.py` lists the tags that never close, and the counter
ignores them.

**Next time.** Counting up and down needs a down for every up. Test the case that has none. The
test is `test_a_picture_in_the_references_does_not_eat_the_appendix`.

---

## 2026-12-06: A step was saved as ending before it started

**What broke.** The database refused to store a step of a run, because its end time came before
its start time.

**How we saw it.** The first real run after the table existed died with
`violates check constraint "run_steps_ends_after_it_starts"`. Thirty tests had passed minutes
before.

**Why.** The start time came from Python and the end time came from the database. The database
clock does not read "now": inside a transaction it reads the moment that transaction opened. Each
test wrote on its own, so the two were close. The real run put both inside one transaction, so the
end time landed in the past.

**Fix.** `src/fynd/pipeline.py` takes both times from Python.

**Next time.** Two times in one row come from one clock. And thirty green tests proved nothing
here, so a ticket is finished only after it runs for real.

---

## 2026-12-06: A run that stopped early hid five years of papers for ever

**What broke.** A run that stopped at its limit still moved the search window forward. The
papers it never read are then out of reach of every later run.

**How we saw it.** The review found it before it ran. Run one searches from 2021 and reads twenty
of thirty papers. Run two searches 2026 only, and the other ten are gone.

**Why.** One rule said "start from the last run that finished". Another rule said "stop at four
proposals". The first rule read "finished" as "read everything", and that stopped being true on
the day the second rule arrived.

**Fix.** `src/fynd/pipeline.py` records `capped` on a run that hit a stop, and `search_since` only
moves the window past a run that was not capped.

**Next time.** A rule that ends work early breaks every rule that assumed the work was complete.
List those rules the same day. The test is `test_a_second_run_searches_from_the_year_of_the_first`.

---

## 2026-12-06: One bad minute at arXiv poisoned the saved answers for ever

**What broke.** An error page was saved as though it were a real answer, and served from then on.
Only deleting the file by hand cleared it.

**How we saw it.** The review found it. Every later run for that search reads the same unusable
page and never asks arXiv again.

**Why.** The code saved the answer first and read it second. In that order a bad answer is kept
exactly like a good one, and one bad minute becomes permanent.

**Fix.** `src/fynd/cache.py` reads the answer first and saves only what made sense. Both adapters
use it.

**Next time.** A cache holds answers you already checked. Check, then write, never the other way
round. The test is `test_an_answer_that_is_not_a_feed_is_not_kept`.

---

## 2026-12-07: Not a bug, and it looked exactly like one

**What broke.** Nothing in Fynd. Twenty three tests failed in setup and the suite took fifteen
minutes.

**How we saw it.** Every test that needs the database failed. The nineteen that need no database
passed. That split is the clue.

**Why.** The route to the database stopped answering, so each test waited sixty seconds for a
connection and gave up.

**Fix.** None. It came back on its own after a few minutes.

**Next time.** Before reading any test output, try one connection on its own:

```
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import psycopg; from fynd.cli import database_url; print(psycopg.connect(database_url(), connect_timeout=15).execute('select 1').fetchone())"
```
