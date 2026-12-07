# The bug log

Every bug that reached the code. Each entry is written for a tired person at two in the morning.
You must be able to read one entry and understand it without opening another file.

Newest first. Each entry answers five questions, in this order.

1. What broke, in one sentence.
2. How it showed up. This is what a person saw.
3. Why it happened. This is the cause and not the symptom.
4. The fix.
5. How we stop this kind of bug. Name a habit or a test. Never write "be careful".

When a defect reaches a file that ships, add an entry. A typo caught while you type is not a bug.

---

## 2026-12-07: A refusal from arXiv marked twenty papers unreadable

**What broke.** The full text reader treated every refusal from arXiv as "this paper has no free
copy". A paper that is fine gets written off for ninety days.

**How it showed up.** Not in a run. The code review of issue 6 found it first.

Here is the damage it does. When arXiv dislikes a client, it answers 403. One example is a client
that asks too fast. One 403 inside a run of twenty papers sets `papers.outcome` to `unreadable`
on all twenty. It also sets `retry_after` to ninety days ahead. No later run reads those papers
until March.

**Why it happened.** The code asked the wrong question. It held a list of answers that mean "the
server is busy", which was 429, 500, 502, 503 and 504. It treated every other answer as a missing
paper. 403 is not in that list, and neither are 401 and 400, so all three became "missing".

I built the list from the answers I expected. The right list comes from the meaning. Only 404 and
410 are facts about the paper. Every other refusal is a fact about the asker or the server.

**The fix.** `src/fynd/fulltext.py` now names the two answers that mean the paper is missing. It
raises every other refusal to the caller. `discover` catches it, leaves the paper `pending`, and
moves to the next paper.

**How we stop this kind.** Test the category, not the example. The test is
`test_a_refusal_is_never_mistaken_for_a_missing_paper`. When you add an outside service, write
down which answers are facts about the thing you asked for. Write down which answers are facts
about you.

---

## 2026-12-07: A timeout ended the whole run and threw away finished work

**What broke.** The full text reader tried a busy server again. It never tried a slow server
again, so one timeout ended the run.

**How it showed up.** The same review found it.

The failure looks like this. A run writes two proposals. The third paper times out. The run dies
with a `TimeoutError`, the run row says `failed`, and both proposals disappear with the rollback.

**Why it happened.** The retry loop caught `urllib.error.HTTPError`. That is the error for an
answer the server sent. A timeout sends no answer at all. It raises `TimeoutError` or
`urllib.error.URLError`, and the loop never saw either one. One of those classes is the parent of
the other, and both look alike in a traceback, which is why the narrow one was easy to write.

**The fix.** The loop now catches `URLError` and `TimeoutError` as well. It tries three times and
then hands the error on. `discover` counts the paper as `unreachable`, writes a `run_steps` row,
leaves the paper `pending`, and carries on.

**How we stop this kind.** Every call to an outside service gets a test for "the service never
answered". A test for "the service said no" is not enough. The 27 November decision already said
that a timeout is not a fact about the paper. The rule existed and the code ignored it.

---

## 2026-12-07: A picture in the reference list deleted the rest of the paper

**What broke.** The reader that pulls words out of an arXiv page met a picture inside the
reference list and stopped reading. It returned a paper with no appendix and raised nothing.

**How it showed up.** The review found it, with a page that repeats it.

Silent is the word that matters here. Nothing fails, nothing is logged, and the text ends early.
Fynd then pays a model to read half a paper.

**Why it happened.** The reader skips the parts of a page that are not the paper, such as the
reference list. It counts how deep it sits. Every tag that opens adds one. Every tag that closes
takes one away. When the count falls back to where it started, the skip ends.

Some tags never close. `<img>`, `<br>` and `<hr>` are complete on their own. The counter added one
for `<img>` and never took it away. The count stayed one too high, so the skip never ended, and
every word after it went in the bin. arXiv writes that exact tag for mathematics it cannot draw
another way. It appears inside reference titles too, so this fires on real papers.

**The fix.** `VOID_TAGS` in `src/fynd/fulltext.py` lists the tags that never close, and the
counter ignores them.

**How we stop this kind.** If code counts up and down to track state, write the test where the
count only goes up. The test is `test_a_picture_in_the_references_does_not_eat_the_appendix`.

---

## 2026-12-06: A step was recorded as ending before it started

**What broke.** Writing a `run_steps` row failed on a check constraint. The end time sat earlier
than the start time.

**How it showed up.** The first real run after the table was added died with this line:

```
new row for relation "run_steps" violates check constraint "run_steps_ends_after_it_starts"
```

Thirty tests had passed minutes earlier.

**Why it happened.** The start time came from Python. The end time came from Postgres `now()`.

`now()` is not the current time. It is the time the current transaction opened. Until that transaction
ends, the value does not change. Each test write committed on its own, so `now()` stayed close to
the real clock and the tests passed. The real run put both records inside one transaction that
opened seconds earlier, so the end time landed in the past.

**The fix.** Both times now come from one clock, which is Python's.

**How we stop this kind.** Never mix two clocks in one row.

The larger lesson is the reason this entry exists. Thirty green tests missed it. One run against
the real database found it in a second. A ticket is finished only after it runs for real.

---

## 2026-12-06: A run that stopped early put five years of papers out of reach

**What broke.** The search window moved forward past papers the run never read. No later run finds
those papers again.

**How it showed up.** The review found it before it ran.

The sequence runs like this. Run one searches from 2021, finds thirty papers, reads twenty, uses
four, and stops. Run two then searches 2026 only, because run one "finished". Every unread paper
from 2021 to 2025 is now invisible to every future run.

**Why it happened.** Two rules were written weeks apart, and nobody read them side by side. The
window rule says a run starts from the last run that finished. The stop rule says a run ends as
soon as it holds four proposals.

Each rule is sensible. Together they lose data. "Finished" was taken to mean "read everything",
and that stopped being true on the day the stops arrived.

**The fix.** A run that hits a stop records `capped` in its step counts. The window only moves
past a run that was not capped.

**How we stop this kind.** After you add a rule that ends work early, read every rule that assumes
the work was complete. Here the pair to read together is `search_since` and the two stops inside
`discover`.

---

## 2026-12-06: A saved error page stayed in the cache for ever

**What broke.** The disk cache kept whatever arXiv sent, an error page included. It then served
that page for ever. Only deleting the file by hand removed it.

**How it showed up.** The review found it.

The shape is this. arXiv has a bad minute. The answer is an HTML error page. The cache saves it
under the name of a real search. Every later run for that search fails to read it. Nothing asks arXiv again.

**Why it happened.** The code saved the answer and then parsed it. In that order a bad answer gets
the same treatment as a good one, and the cache turns one bad minute into a permanent fault.

**The fix.** `src/fynd/cache.py` parses first and writes only what parsed. Both adapters use it.

**How we stop this kind.** A cache holds answers you already checked. Check, then write. Never the
other way round.

---

## 2026-12-07: Not a bug, and it looked exactly like one

**What happened.** Twenty three tests errored in setup, and the suite took fifteen minutes.

**Why.** The route to Neon stopped answering. Every database test waited sixty seconds for a
connection and gave up. Nothing in Fynd took part. The nineteen tests that need no database all
passed, and that split is the clue that points away from the code.

**What to do next time.** Before you read any test output, try one connection on its own:

```
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import psycopg; from fynd.cli import database_url; print(psycopg.connect(database_url(), connect_timeout=15).execute('select 1').fetchone())"
```

If that times out, the problem is the network or the host, and the test output tells you nothing.
The route came back on its own after a few minutes.
