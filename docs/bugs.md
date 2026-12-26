# The bug log

One entry per defect that reached a file that ships. Read one entry in under a minute, at two in
the morning, and understand it without opening another file.

Newest first. Five parts each, in this order.

1. **What broke.** What the code did, with the real values in it.
2. **How we saw it.** What a person actually read on a screen.
3. **Why.** The rule the code followed, and the case nobody planned for.
4. **Fix.** The new rule, then the files.
5. **Next time.** One blunt instruction you can follow without reading the entry again.

The title names the exact values: the status code, the host, the column that changed, the cost.
Name no functions. Say what the code did, with verbs.

A last section, **Not bugs**, holds the failures that were not ours. They are here because they
cost an hour each time, and because the fastest way to recognize one is to have read the last.

---

## 2026-12-25: A paper filed under "Applications" was printed to students as "time series and forecasting"

**What broke.** Every paper arXiv files under `stat.AP` or `stat.ME` reached an idea page carrying
the words "time series and forecasting". arXiv calls those two codes "Applications" and
"Methodology". They are catch-all statistics buckets, so a paper on clinical trial design would
have been handed to a student under a name about time.

**How we saw it.** Reading the twelve rows of the mapping against arXiv's own published list. The
call the pipeline makes for every paper answered like this:

```
stat.AP  -> time series and forecasting
stat.ME  -> time series and forecasting
eess.SP  -> time series and forecasting
```

**Why.** One piece of text did two jobs. It had to be an exact translation of arXiv's name, and it
had to be a word a student recognises, and no single string is both. Nobody could see the clash,
because the file held only our words and never arXiv's, so there was nothing to compare against.

**Fix.** Each arXiv code now has one row holding four things: the code, arXiv's own words for it,
the shelf a student browses by, and one sentence saying why the code sits on that shelf. A shelf
cannot exist without a reason. `stat.AP` and `stat.ME` have no row, so they land on "other", and
`eess.SP` became its own shelf, "signal processing". The idea page prints the shelf and arXiv's
label under it. Files: `src/fynd/domains.py`, `src/fynd/publish.py`, `src/fynd/seed.py`,
`web/lib/site.ts`, `web/app/proposals/[id]/page.tsx`.

**Next time.** Before you rename somebody else's word, put their word in the file next to yours.
You cannot spot a bad translation when only one side is written down.

---

## 2026-12-25: One paper became all four ideas a run published, and nothing stopped it

**What broke.** The agriculture run of 25 December found 49 papers, read one, and turned four of
that paper's five gap sentences into four separate ideas. A student browsing agriculture would
see four ideas that are one paper cut into quarters.

**How we saw it.** The run summary said four proposals, and joining the proposals to their papers
gave the same arXiv id four times:

```
2601.02065  Routing Farmer Questions Between Manuals and Live Feeds
2601.02065  Catching Bad Bengali Translations Before They Break Answers
2601.02065  Cutting Response Time in a Farm Advice Chatbot
2601.02065  Normalising Bengali Dialect Writing Before Standard Bengali
```

**Why.** The run stops at four proposals. The design assumed a paper gives one gap, and a real
limitations section lists five, one per subsection. The stop counts proposals, so the first
readable paper filled the whole run and the other 48 papers were never opened.

**Fix.** A paper gives at most one idea per run. Its remaining sentences stay stored, and the next
run in that field writes them before it pays to read anything new. Two rules were wrong, not one:
the gap loop counted only ideas, and every written proposal marked its paper `used`, which is a
settled outcome, so the four unread sentences would have been shut away for good. The paper is now
marked `used` only once every sentence it gave has a proposal. `src/fynd/pipeline.py`, and the run
summary in `src/fynd/cli.py` now says how many papers the ideas came from. (issue 54)

**Next time.** When a step can produce many of a thing, count them per source, not only in total.
A goal stop that counts outputs will take them all from one input.

---

## 2026-12-25: The public catalog showed three research areas the pipeline cannot produce

**What broke.** The example data that the live site serves carried "applied machine learning",
"deployment and monitoring" and "retrieval and agents". No run can write any of those three. The
shelf list holds twelve names and none of them is in it.

**How we saw it.** Reading the labels out of the file that builds the pages:

```
grep -o '"research_domain": "[^"]*"' web/data/site.example.json | sort -u
```

**Why.** The example file was written by hand to look right, and nothing checked it against the
list the pipeline can produce. The pages check the shape of the file and not the values in it.

**Fix.** The example ideas now carry real shelves, with the matching arXiv code and name beside
them. Files: `web/data/site.example.json`, `web/data/site.json`.

**Next time.** Example data is data. Make it come from the same list the real thing comes from, or
it will say something the real thing never can.

---

## 2026-12-25: A Sentry example API route stopped the whole site building

**What broke.** `npm run build` failed. No pages were written at all, so no deploy could happen.

**How we saw it.**

```
Error: export const dynamic = "force-static"/export const revalidate not configured on route
"/api/sentry-example-api" with "output: export"
Build error occurred
```

**Why.** The Sentry setup wizard writes files for an app that runs on a server, including a test
API route. This site is a static export, which has no server at all, so a route handler has
nowhere to run and the export refuses it.

**Fix.** The route, the example page, the server config and the instrumentation file were deleted.
`global-error.tsx` stayed, because a crash inside a React render really does need it. Files:
`web/app/global-error.tsx`.

**Next time.** A setup wizard writes for the common shape of a framework. This project is the
uncommon shape. Build immediately after running one, and delete what the build refuses.

---

## 2026-12-07: A foreign key on run_steps.paper_id refused every row, because the two connections cannot see each other

**What broke.** A new column on the record of a run pointed at the papers table with a foreign
key. Every run then died on the first paper it read, because the row it wrote named a paper the
database said did not exist.

**How we saw it.** Eight tests failed within a minute of the migration, all with the same line:

```
insert or update on table "run_steps" violates foreign key constraint "run_steps_paper_id_fkey"
DETAIL: Key (paper_id)=(ed791982ab...) is not present in table "papers".
```

**Why.** A run writes through two connections on purpose. The work goes on one, inside a
transaction that a failed run throws away. The record of the run goes on the other, which commits
each line on its own so the record survives that rollback. A connection cannot see rows another
connection has not committed. The paper existed, and the connection writing the record could not
see it.

**Fix.** The column keeps the id and drops the key. The file is
`src/fynd/migrations/004_run_steps_paper.sql`, and the comment there says why it is the only id in
the schema without one.

**Next time.** Two connections cannot be joined by a foreign key. Before adding one, ask which
connection writes each side, and whether one of them is allowed to disappear.

---

## 2026-12-07: 403 from arxiv.org/html was handled like 404, so the paper was filed as unreadable and parked for ninety days

**What broke.** arXiv answers 403 when it refuses the request itself, for example after too many
requests from one address. That answer says nothing about the paper, and the paper is usually
still there and still readable. Fynd read 403 as "no readable copy exists", filed the paper as
unreadable, and parked it for ninety days.

**How we saw it.** No run hit it. The review of issue 6 read the list of answers the code tries
again, which is 429, 500, 502, 503 and 504. It then asked what the code does with 403. It does
the same thing it does with 404: gives up on the paper and files it as unreadable.

**Why.** The code split answers two ways. "Try again later" was 429, 500, 502, 503 and 504.
Everything else, which includes 400 bad request, 401 not signed in and 403 forbidden, was taken
as proof that the paper is missing. Only two answers are that proof: 404 no such page, and 410
gone for good.

We planned for two cases: arXiv rate limiting us or being temporarily unavailable, which is 429
and 503, and arXiv holding no HTML rendering of that paper, which is 404. We never planned for
the third one: arXiv forbidding the request itself, which is 403, for example after too many
requests from one address.

**Fix.** Only 404 and 410 now mean the paper is missing. Every other refusal is tried three
times. It is then raised as an error for the run to deal with, and nothing is written down about
the paper. The run leaves that paper's record saying pending, and moves to the next paper. The two
files are `src/fynd/fulltext.py` and `src/fynd/pipeline.py`.

**Next time.** Never let "everything else" carry a meaning. Name the answers that mean
something, which here are 404 and 410, and let every other answer change nothing. An answer you
did not plan for is unknown, and unknown must never be written down as a fact.

---

## 2026-12-07: A read timeout from arxiv.org/html ended the whole run, and two finished proposals were rolled back with it

**What broke.** A request to arxiv.org/html waited sixty seconds and got nothing back. That ended
the run. Two proposals the run had already written and scored went away with it. The work of a
run lives in one transaction, and a dead run rolls that transaction back.

**How we saw it.** No run hit it. The review of issue 6 read the retry code. It waits for an
answer that says "busy", and nothing at all catches an answer that never arrives.

**Why.** A server that refuses you still sends an answer, and Python raises one kind of error for
that. A server that goes quiet sends nothing, and Python raises a different kind: a read timeout,
a refused connection, a name that does not resolve. The retry only knew the first kind.

We planned for arXiv saying no. We never planned for arXiv saying nothing.

**Fix.** The retry now covers silence as well as a refusal. After three tries it raises the error,
and the run treats that paper as unreached: the record stays pending, the run counts it, and the
next paper starts. The two files are `src/fynd/fulltext.py` and `src/fynd/pipeline.py`.

**Next time.** One paper is allowed to fail. A run is not. Any call to an outside service that
can hang must leave the loop able to carry on without it.

---

## 2026-12-07: An img tag inside the reference list stopped the reader, so every word after the references was dropped

**What broke.** Fynd reads the words of a paper out of the arXiv page, and skips the reference
list. A sentence quoted from a reference is another author's title and not a gap. One `<img>`
tag inside that reference list stopped the reader from ever leaving the skip. The conclusion and
the appendix were thrown away with the references.

**How we saw it.** No error, no log line, nothing red. The text handed to the model was just
shorter than the paper. The review of issue 6 found it, with a page that repeats it.

**Why.** To leave a skipped part, the reader counts tags. Every tag that opens adds one. Every
tag that closes takes one away. When the count comes back down to where the skip started, the
skip ends.

`<img>`, `<br>` and `<hr>` never close. The count went up and never came down.

**Fix.** Those tags are now listed as tags that never close, and the counter ignores them. The
file is `src/fynd/fulltext.py`.

**Next time.** Counting up and down is safe only if every up has a down. HTML has tags that
never close. Before you write a count over HTML, list those tags.

---

## 2026-12-06: Postgres now() inside one transaction wrote a step that ended before it started, and the insert was refused

**What broke.** Every step of a run writes a row with a start time and an end time. The start time
came from Python and the end time came from the database. For a run whose records all sat inside
one transaction, the end time landed in the past, and the database refused the row.

**How we saw it.** The first real run after the table existed stopped with this line:

```
new row for relation "run_steps" violates check constraint "run_steps_ends_after_it_starts"
```

Thirty tests had passed minutes earlier.

**Why.** `now()` in Postgres does not read the clock. It reads the moment the current transaction
opened, and it returns that same value until the transaction ends. In the tests each write was its
own transaction, so `now()` stayed close to the real clock and nothing looked wrong. The real run
opened one transaction and kept it open, so `now()` froze at a moment before the steps ran.

**Fix.** Both times come from Python, which is one clock. The file is `src/fynd/pipeline.py`.

**Next time.** Two times that get compared come from one clock. And thirty green tests proved
nothing here, so a ticket is finished only after it runs for real.

---

## 2026-12-06: A run that stopped at four proposals still moved its search window, hiding the papers from 2021 to 2025 for ever

**What broke.** A run searches papers published since the last run that finished. A run also stops
as soon as it has four proposals. A run that stopped early still counted as finished. The next run
then started its search after it, and the papers the first run never opened are out of reach of
every future run.

**How we saw it.** No run hit it. The review of issue 5 put the two rules side by side: run one
searches from 2021 and reads twenty of the thirty papers it found, run two searches 2026 only, and
the other ten are gone.

**Why.** "Finished" meant "read everything it found" on the day the window rule was written. The
stop rule arrived weeks later and made that untrue, and the window rule was never read again.

**Fix.** A run that hits a stop records that it was capped, and the window only moves past a run
that was not capped. The file is `src/fynd/pipeline.py`.

**Next time.** A new rule that ends work early makes every older rule that assumed finished work
wrong. Read those older rules the same day, not later.

---

## 2026-12-06: An arXiv error page was saved to the cache and served for ever, so that search never ran again

**What broke.** Every answer from arXiv is saved to disk so a repeated search costs nothing. The
saving happened before anything checked the answer, so an error page was kept under the name of a
real search. From then on every run read the error page, failed, and never asked arXiv again.

**How we saw it.** No run hit it. The review of issue 5 read the order of the two lines: write the
file, then parse it.

**Why.** A cache is built on the promise that what it holds is a real answer. The code saved first
and checked second, so a bad minute at arXiv became a fault that only a person deleting the file
can clear.

**Fix.** The answer is checked first, and only a good answer is written. Both adapters use the
same code. The file is `src/fynd/cache.py`.

**Next time.** Check, then write. Never the other way round, because a cache turns one bad minute
into a permanent one.

---

# Not bugs

## 2026-12-25: 401 invalid x-api-key ended a run before it spent anything

**What broke.** Nothing in Fynd. A discovery run died on the first paid call.

**How we saw it.**

```
anthropic.AuthenticationError: 401 invalid x-api-key
```

**Why.** The key in `.env` had stopped working. The run had already done the free half, which is
49 papers found and one read, and it failed at the first model call, so nothing was charged.

**Fix.** A new key in `.env`. The same command then finished and wrote four proposals for 17p.

**Next time.** A 401 from the provider is never your code. Check the key before you read the
traceback.

---

## 2026-12-07: Twenty three tests failed in setup because the route to Neon stopped answering

**What broke.** Nothing in Fynd. The suite took fifteen minutes and twenty three tests failed
before any test body ran.

**How we saw it.** Every test that needs the database failed. The nineteen tests that need no
database passed. A direct connection then timed out after sixty seconds.

**Why.** Each failing test waited for a connection that never opened, then gave up. The failure
was the network between this machine and the database host, and it cleared on its own in a few
minutes.

**Fix.** None.

**Next time.** Before reading any test output, open one connection on its own. If that hangs, the
test output tells you nothing about your code.

```
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import psycopg; from fynd.cli import database_url; print(psycopg.connect(database_url(), connect_timeout=15).execute('select 1').fetchone())"
```
