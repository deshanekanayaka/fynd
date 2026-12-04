# Decisions and answers from the design sessions

Newest first. Each entry records the question, the answer, and what it costs to change later.

---

## 2026-12-04: The watched run is the product, and a stranger watches a replay

The home page leads with the run and not with the catalog. A visitor picks a problem domain, starts
a run, and watches it search for papers, read them, check the quotes and write proposals. The
proposals from earlier runs sit below as the record of what the machine already produced.

Nothing in the pipeline changes. The decision of 3 December already pays for a run with the
visitor's own key and already shows each proposal the moment it passes the checks. What changes is
which half the page leads with, and the reason is that a list of four finished rows reads as a
static website, while the same work watched live reads as a system.

A stranger has no key, so a stranger gets a replay. One real run is recorded in full, and the page
plays that recording back step by step when the visitor presses a button. The replay costs nothing,
works when every outside service is down, and cannot be abused, so it is the demonstration and the
own-key run is the real thing behind it.

The replay shows the failures as well as the successes. The paper that returned a 404 and the quote
that failed the strict search and passed the normalized one are the interesting parts, because they
are the evidence that the checks do work.

Free live runs paid for by the owner were weighed and not chosen. A hundred runs of four proposals
each costs about £24, at the measured $0.0766 a proposal and about $1.26 to the pound. That is
affordable. It still breaks when the money runs out or a provider is slow, and the replay has
neither failure. Free live runs can be added later.

Cost to change later: low. The catalog pages of issue 13 are unchanged, and leading with the run is
one page and the order of two sections.

---

## 2026-12-04: A run writes down its own story, because a replay can only show what was stored

A replay is only as good as the record behind it. Today a finished run leaves `discovery_runs`,
`model_calls`, the papers, the quotes and the proposals, which gives the totals and the money. It
does not give the story, so it plays back as a progress bar.

So every run records what happened at each step: the query the search ran, the paper that could not
be read and the reason, the quote that failed the strict search, the number of quotes dropped, the
score the judge gave, and the time each step started and finished. The owner's own offline runs
record the same thing, because one mode is easier to reason about than two.

This work belongs in issues 5 through 8 as each step is built, and not in a ticket after them. A
step that runs before the record exists leaves nothing behind, and the first real runs are the ones
worth replaying.

The cost accepted here is one more table and a write on every step of every run. The write is cheap
beside a paid model call, and the same rows answer a question the project already has, which is why
a run produced nothing.

Cost to change later: moderate. Adding the record after the pipeline is finished means going back
through every step, and the runs that already happened stay unreplayable.

---

## 2026-12-04: The skills the job adverts ask for, written down at last

The owner collected twelve job adverts for artificial intelligence engineering roles and nothing in
this repository recorded what they ask for. They are now counted in
[target-skills.md](../target-skills.md), which is the input every later plan reads.

The finding is not that the plan misses these skills. The plan names almost all of them, and parks
every one of them. The Model Context Protocol server and the move to a cloud platform with
Terraform sit in the Later list of docs/PRD.md. Embeddings reach the file only as a reason to pick
Postgres. The grading rule in docs/retrieval-set-grading-rule.md carries a working retrieval
measurement from the earlier project and nothing uses it.

A skill scheduled for after launch is not in the thing a reader opens, so three of them move into
version 1: retrieval, the agent loop, and the cloud. The entries below say where each one goes.

Cost to change later: none. The file is a list and not a commitment to code.

---

## 2026-12-04: A visitor's run executes on a free scale-to-zero service

A watched run needs a server, and the site is static files on Cloudflare Pages. So the site stays
where it is and the run moves to one small service with an endpoint that streams its steps. The
service scales to zero, which means it stops running, and stops costing, when nobody is using it.

The owner pays nothing after the deploy, so the service has to be free when idle and free in normal
use. AWS Lambda and Google Cloud Run both advertise a permanent free allowance rather than a twelve
month trial, and both scale to zero. A four proposal run takes about three and a half minutes, which
fits inside the limits of either.

Terraform describes whichever one is chosen, which is the reason this work moves out of the Later
list and into issue 14. The platform choice waits for issue 14's own design round, because it turns
on how the run streams its progress and not on preference.

Two guards go with it. A budget alert set at zero, and a read of the current free tier page before
the commit, because the terms of a free tier change and a document is not a promise.

Cost to change later: moderate. The service is one container behind one endpoint, and moving it
between the two platforms is a day. Not having it means Option B does not exist.

---

## 2026-12-04: LangGraph on the paper-finding loop, and nowhere else

The 1 December entry left this open. It is now settled in the direction that entry pointed.

The paper-finding part of a run is a loop. A query returns papers, the free checks reject all of
them, and the sensible next move is a different query. That is tool calling with a stopping rule,
which is the one shape LangGraph makes shorter. It goes in issues 5 and 6, with three tools: search
for papers, fetch the full text, check a quote.

The other seven steps stay a straight line, for the reason the 1 December entry gave. A graph over a
straight line holds the run state a second time, and `discovery_runs` already holds it.

Issue 10, the search for software that already exists, uses the same loop and the same tool pattern
rather than its own. One agent pattern in the codebase is worth more than two, so the open question
on issue 10 is closed.

The same three tools are also exposed as a Model Context Protocol server, which the Later list of
docs/PRD.md already wanted. Writing the tools once and serving them twice is why that work moves
forward rather than waiting.

Cost to change later: low. The loop sits behind the existing seams, so replacing the framework is
one file.

---

## 2026-12-04: The vector search ranks papers before it merges gaps

Two jobs want embeddings. Merging gap sentences that repeat is issue 9. Ranking the papers a query
returns is the job docs/retrieval-set-grading-rule.md already measures, with 60 graded papers. It
measures two things. Recall is the share of the relevant papers the ranking found. nDCG scores the
ranking for putting the better papers higher.

Ranking goes first, because the measurement exists. A number computed against a graded set on the
first try is worth more than a feature with no number, and the rule itself says what a grade of 0, 1
and 2 mean. Issue 9 then reuses the same vectors to merge.

The vectors live in the Postgres database the project already has, through the pgvector extension
named in the 1 December entry on Postgres. No separate search service joins the diagram.

Cost to change later: low. The column and the index are a migration, and the ranking sits inside the
loop of issues 5 and 6.

---

## 2026-12-04: The seed catalog grows to five problem domains

The 3 December entry put the launch sample at one problem domain and four proposals, on the grounds
that filling more costs money the project does not have. The measurement in the same session says
one proposal costs $0.0766, so a hundred proposals cost about £6, which the ten pound cap of NFR15
already allows.

So the sample is five problem domains of about twenty proposals. Five is enough for the domain
filters to do visible work, and twenty rows is the page length the 26 November entry on pagination
was written for.

This reverses the correction added to that pagination entry on 3 December, which said the launch
target is one problem domain and four proposals. The trigger for building pagination does not move.
It is still about 50 proposals in one problem domain.

This is the owner's own money and his own runs, once, before launch. It does not change who pays for
a visitor's run.

Cost to change later: none in code. It is a longer run of the same pipeline.

---

## 2026-12-04: The run record is the trace, and the same events also go to Langfuse

Issue 27 writes a `run_steps` row for every step of every run. That table is what the replay reads,
so it stays whatever else is added.

A hosted tracing tool cannot be replayed out of the project's own database, which is why it does not
replace the table. It does answer a different question, which is what the last hundred runs looked
like, and six of the twelve adverts ask for exactly that. So each step event is written twice, once
to `run_steps` and once to Langfuse.

The second write is a few lines behind the same seam, and it fails without stopping a run, because a
trace is not the work. This is NFR23 in docs/PRD.md.

Cost to change later: low. Dropping the second write is deleting one call.

---

## 2026-12-03: The product shape, and who pays for a run

Fynd is not a thesis submission. The owner has graduated, and the project exists to show artificial
intelligence engineering work to employers. That changes what the catalog has to be. Filling many
problem domains with checked proposals costs money the project does not have, so the catalog
becomes a small sample the owner pays for once, and the rest is produced on demand.

A visitor who wants more brings their own model key. Their run searches for papers, finds the gap
sentences, writes the proposals and scores them, and every call in it is paid for by their key. The
page shows each proposal the moment it passes the checks, so a visitor reads the first one while the
fourth is still being written.

What a visitor's run produces joins the catalog. It does not stay private to them. Every visitor
who brings a key therefore fills a problem domain for the owner, and the free sample grows instead
of staying frozen at whatever the owner could afford once. The cost accepted here is that strangers'
runs write to the thing the project publishes.

The launch sample is one problem domain and four proposals. One domain is enough to show the
filters work, and four is enough to show a real page.

Cost to change later: the pipeline is the same either way. Both shapes search for papers, find a
gap, write a proposal and score it. What changes is what starts a run and what happens to the
result, which is one page and some text in docs/PRD.md.

---

## 2026-12-03: No person reviews a proposal after launch, so the score is the gate

The owner will not review proposals after the project is deployed, and will not add them by hand.
A review queue only works if somebody works it, so the queue stops being the gate.

The gate is the judge score. A proposal scoring 8 or above out of ten joins the catalog on its own.
A proposal below that does not. Every proposal carries a line saying it was produced and checked
automatically.

This is issue 22, which was written for later and is now required for version 1. Issue 22 already
holds the shape: a configuration flag, off by default, that has no effect unless the recorded exam
result met the switch rule. The change is that the recorded result is now kept per provider, so a
provider that failed the exam cannot publish automatically even when a visitor picks it. The admin
review screen in issue 15 largely leaves version 1 with it.

One piece of work by hand survives, and the owner accepted it. Issue 16 needs twenty proposals with
the owner's verdict beside each one, because that is the only way to know the judge agrees with the
owner rather than with itself. That grading happens once, before launch.

The risk is named in issue 22 already. A wrong score reaches students with nobody in between.

Cost to change later: low in code and high in trust. Turning the flag off sends every proposal back
to a queue, and the queue has to exist to go back to.

---

## 2026-12-03: Three providers measured before launch, and the visitor picks one

The owner will hold no key of his own after launch, so every call a visitor's run makes is paid for
by the visitor. The gate cannot be a model the owner pays for.

Instead, each provider is measured once against the twenty graded proposals of issue 16, and the
exam result is recorded per provider. A visitor can only pick a provider that passed. The numbers
go on the site, so a visitor chooses with accuracy, cost and speed in front of them.

A note on what a visitor's choice changes. A provider's price tier changes rate limits and
throughput. It does not change the quality of an answer. What changes quality is the model, so the
real choice is between Claude, ChatGPT and Gemini.

The `Models` seam grows a provider dimension. The comment in `src/fynd/adapters.py` saying that one
account, one key and one bill sit behind every paid call is no longer true.

Cost to change later: the seam is one file, so adding a provider is contained. The exam is one run
per provider.

---

## 2026-12-03: One model per step, with the measured numbers

Measured against arXiv 2610.04456v1, a crop disease benchmark paper of 5445 words, open access
under CC BY 4.0. The scripts are on branch `prototype/cost-of-one-proposal`.

Finding the gap sentences on the same paper and the same prompt:

| Model | Quotes | Really in the paper | Cost | Time |
|---|---|---|---|---|
| claude-opus-5 | 38 | 38 | $0.2485 | 61s |
| claude-sonnet-5 | 24 | 23 | $0.0748 | 30s |
| claude-haiku-4-5 | 9 | 9 | $0.0170 | 11s |

The cheap model trades how many it finds for how many are real. That costs nothing here, because
one gap sentence per paper is all a proposal needs. Over four more papers of different kinds, Haiku
returned at least one real gap sentence on every one.

So one model per step:

| Step | Model | Why |
|---|---|---|
| find_gap_sentences | claude-haiku-4-5 | Copying sentences out of a paper, not judging |
| write_proposal | claude-opus-5 | What a student reads and takes to a supervisor |
| plain_summary | claude-haiku-4-5 | The simplest work in the pipeline |
| judge | claude-opus-5 | The only thing between a weak idea and the public page |

One proposal then costs $0.0766 and takes 53 seconds across four paid calls, against $0.34 and 117
seconds with the strong model on every step. Four proposals, the launch sample, is about $0.31. Ten
pounds is roughly 164 proposals. A visitor asking for four ideas waits about three and a half
minutes and spends about thirty one cents.

What this means for issue 4. The ten pound cap governs only runs the owner starts himself, because
a visitor's run spends a visitor's money. The ticket's real value turned out to be the measurement
and not the ceiling.

Cost to change later: one table. The step and the model are data, not code.

---

## 2026-12-03: The quote check decides more than the model does

Every cited sentence must appear in the paper. How that comparison is made turned out to matter
more than which model produced the sentence.

A character for character search said a cheap model invented eleven sentences across four papers.
Every one of those sentences is in the paper. Three things differ between a sentence as a model
quotes it and the same sentence as the extracted text holds it, and none of them changes a word.
The paper carries curly quotation marks and long dashes where the model writes plain ones. Stripping
HTML tags leaves stray spaces, as in "Finally , issues". And the paper writes "field conditions
[29]." where a model quoting it writes "field conditions.", because a reference marker is not part
of the sentence.

So the check normalizes runs of whitespace, typography, and reference markers, and then requires an
exact match. It normalizes nothing else, so a reworded sentence still fails.

Measured on the worst of the papers, a review: 28 of 35 quotes passed the strict search, and 35 of
35 passed the normalized one. Across four papers it went from 49 of 62 to 61 of 62. The one that
still fails is a real rewording.

A failed quote drops that quote and keeps the paper, because the other quotes from the same paper
passed in every run. The number dropped is recorded, so issue 16 can read the rate instead of
guessing it.

The check is `prototype/quote_check.py` today, and it belongs in the real adapter of issue 7.

Cost to change later: one function. Changing it changes what reaches a page, so it needs its own
test.

---

## 2026-12-03: Searching for papers is cheaper than reading them

Two facts from the same runs, both of which shape issue 5 and issue 6.

Finding papers through the arXiv API is free and fast. One of the five papers chosen had no HTML
version at all and returned a 404, so one paper in five could not be read. That is the problem issue
6 exists to solve, and it is now measured rather than assumed.

Reading the body text matters and the abstract is not enough. Of the gap sentences the runs found,
most sit in the introduction, the existing work section, the results and the conclusion. A pipeline
reading abstracts would miss them.

Cost to change later: issue 6 already plans arXiv HTML first, then PubMed Central, then a parser.

---

## 2026-12-03: One transaction per proposal, not per run

The entry of 1 December said a run that dies keeps its record and nothing else. That was written for
a run nobody watches, where throwing the work away costs a retry. A student now watches their own
run and sees each proposal the moment it passes, so a proposal has to be committed while the run is
still going.

What the 1 December rule protects against is a `proposals` row with no `quotes` row behind it, which
is damage at the level of one proposal and not one run. So the unit becomes one proposal. One
transaction wraps that proposal's own rows: the quote, the proposal, the `proposal_quotes` link, the
`existing_solutions` rows and the paper's outcome. A proposal is then whole or absent, and a run that
dies keeps the whole proposals it finished.

The same rule covers the owner's own offline runs. Two modes would be harder to reason about than
one, and a finished proposal is equally valid whoever started the run.

What stays from 1 December: the record of the run still rides on the `bookkeeping` connection, so a
failed run still says why it failed, and the `model_calls` rows still survive, because the money was
spent either way.

Cost to change later: moderate. It moves the transaction boundary inside `discover`, and the test
fixtures depend on where that boundary sits. It is cheaper now than after a front end exists.

---

## 2026-12-03: A visitor's key is never stored

A visitor's model key is held in memory for the length of their run. It is never written to the
database, never written to a log, and never put near a `model_calls` row. A visitor pastes it again
on their next visit.

Storing it would make Fynd a store of other people's credentials, which needs encryption at rest, a
plan for a breach, and a reason to exist. The only thing it buys is saving a paste. The run already
happens while the visitor watches it, so holding the key for that long is enough.

Cost to change later: low to keep, high to reverse. Deciding later to store keys adds encryption, a
deletion path and a privacy notice.

---

## 2026-12-03: The other two providers are measured inside issue 16

Only Claude has numbers. ChatGPT and Gemini are measured as part of issue 16, the judge exam, and
not before it.

The numbers that go on a public page have to come from the twenty graded proposals, or they are one
run on one paper. That graded set does not exist yet, so measuring now would produce numbers to
throw away. The Claude numbers already did their job, which was saying what a proposal costs.

Cost to change later: none. It is a question of when.

---

## 2026-12-03: The review queue already exists, so the screen does not

Issue 22 promises that turning the automatic flag off sends every proposal back to the queue.
Nothing has to be built for that. `proposals.status` is a generated column, so a proposal with no
`published_at` and no `reject_reason` is already queued. The queue is the table.

What issue 15 would have added is a screen to work the queue, and with nobody reviewing after
launch, the screen has no user. Issue 15 is closed. The one piece of human work that survives is
grading twenty proposals for the judge exam, which needs a command that shows one proposal and
records a verdict, and that belongs in issue 16.

Cost to change later: low. The queue is already in the database, so a screen can be built over it
whenever a person needs one.

---

## 2026-12-03: Two connections, and what psycopg does with a transaction block

The record of a run rides on its own connection, as the entry of 1 December asked for. The bundle
now holds two connections. `connection` carries the work, and the caller owns that transaction.
`bookkeeping` commits each statement on its own, and it carries the `discovery_runs` row and the
`model_calls` rows.

The `model_calls` rows moved with it. The call was paid for whatever happens next, and the ten
pound monthly cap is counted from these rows, so a row thrown away with the work would hide real
money.

The cost of the second connection is paid by the tests. A committed `discovery_runs` row points at
`problem_domains.name` by foreign key, and Postgres cannot see a row that another connection has
not committed, so the three rows a run needs are now committed by the fixture and deleted after the
test. The delete has to run after the work transaction ends, or it waits on that transaction's lock
and the test hangs.

The review on 3 December found the reason the earlier promise failed. In psycopg a
`with connection.transaction()` block is a savepoint only when another transaction block already
holds the connection. When it is the outermost block it commits at the end. The pipeline opens one
block per step, so with no caller holding a transaction every step committed on its own, and the
tests had been leaving their rows in the database. The fixture now opens the outer block the real
caller owns, which is what turns each step into a savepoint.

Cost to change later: low. Two fields in one dataclass, and the three bookkeeping functions name
the connection they take.

---

## 2026-12-01: A crashed run keeps its record and nothing else

A run that dies halfway throws away every row it wrote. It keeps one row, the `discovery_runs` row
saying it failed, with the reason and the counts of how far it got. The work is thrown away because
half an idea in the database is worse than no idea. A retry from a clean slate is also easy to
reason about. The record is kept because the next morning the only question is why last night's run died.

The record needs its own connection. The run's own transaction is rolled back, so a row written
inside it would go with everything else.

The cost is accepted and named here. Step 3 is a paid model call, so a crash at step 9 throws away
gap sentences that were already paid for. The retry pays for them again, and that counts against
the ten pound monthly cap.

The code review on 1 December found that the earlier promise, that a crashed run keeps the rows its
earlier steps wrote, was never true. Nothing committed, so an exception reaching the caller rolled
back the failure record too. Measured: a run forced to trip a foreign key left zero rows behind.

Cost to change later: low. This is where the commit sits in one command.

---

## 2026-12-01: LangChain in the models adapter, LangGraph only if issue 10 earns it

Fynd is an artificial intelligence engineering project, so the owner wants these two tools used where
they genuinely fit, and nowhere else.

LangChain goes in the `Models` adapter. It fills a `ProposalDraft` straight from a reply instead of
the pipeline parsing one by hand, and it reports the tokens and the cost that the `model_calls` row
needs. That is glue the project would otherwise write and test itself.

LangGraph is not used for the nine step run. A run is a straight line whose state already lives in
`discovery_runs` and `papers`, and a graph would hold that state a second time.

LangGraph is an open question for issue 10, the search for software that already exists. That search
is a loop with tools and a stopping rule, which is the shape LangGraph is for. The decision waits for
issue 10's own design round, and it turns on a count. One source and three tries is forty lines of
plain Python. Several sources with branching and retries pays for the framework.

Neither tool makes the output more accurate. Accuracy comes from the prompts, the four free checks
and the judge.

Cost to change later: the `Models` adapter is one file behind a seam, so swapping the library is a
day. Putting a graph in afterwards is also contained, because the loop would live behind the same
`SolutionSearch` seam.

---

## 2026-11-30: The walking skeleton, and the four choices behind it

Issue 3 builds the walking skeleton (a thin version of the whole path, end to end, with every
outside service faked). The per-ticket drawings live in their own file,
[tickets.excalidraw](./tickets.excalidraw), away from the six system sections. Its Issue 3 section
draws the four choices side by side, with what each one buys and costs. From now on every ticket gets a section in that shape, because the
owner reads the drawing before the code and needs the rejected options as well as the chosen one.

The host takes the whole site rather than one page at a time. The real host is the Next.js static
export, which takes the data and works out the files itself, so three calls that each write one page
would be code issue 19 deletes.

A discovery run is one function with nine numbered steps, not nine functions. Order is the weakest
reason to split code, seven of the nine steps are one line today, and issues 7 to 12 each carve out
their own step once it holds something.

The database connection rides inside the adapters bundle. That keeps the signature the ticket names,
discover(problem_domain, adapters), and the bundle already means everything outside Fynd that a
command touches.

Each step writes inside its own savepoint (a small undo point inside a database transaction).
Without one, a database error aborts the transaction and the update that records the failure throws
InFailedSqlTransaction, which replaces the real cause.
That was measured against the real database on 29 November by leaving out a research domain row so
step 9 tripped a foreign key. The counts say how far the run got, and migration 002 adds a
failure_reason column for the error itself. The counts are taken after each savepoint closes, so a
crash cannot leave a count of rows that are no longer there.

Corrected on 3 December. This paragraph used to say that the rows the earlier steps wrote stay.
They do not. The entry of 1 December explains why, and the entry of 3 December explains the part
psycopg plays in it.

Cost to change later: the seams (each line where Fynd's code stops and an outside service starts)
are a day while the adapters are still stubs (the fakes that stand behind a seam), because only the
adapter files and the one call site change. The savepoints are an hour. The failure_reason column
after data exists is a migration.

---

## 2026-11-29: Four guards the review found, and a time on every model call

A code review of the first migration found four gaps. Each one is now a line of SQL, and each
follows the pattern already used for `status` and `outcome`, which is to let the database refuse
what must never be stored.

`model_calls` now records `called_at`. The cap is a monthly sum, and the table held no time of its
own, so a month could only be worked out from the run that made the call. A run that crosses
midnight on the last day of the month would put its calls in the wrong month, and a call made from
the review screen belongs to no run at all.

`judge_score` must be between 0 and 10. Every other column with a fixed vocabulary already had a
check, and this one did not, so 80 from a parsing slip would have sorted to the top of the review
queue with nothing to flag it. The owner settled the range on 29 November 2026, choosing 0 to 10
because it is the simpler scale to read. The column stays `numeric` rather than `integer`, so a
score of 7.5 is allowed. That matters, because the owner reads only the proposals near the cut
line, and whole numbers make that band coarser.

`decisions.reason` now accepts null, and a rejection must still carry one. The check names null
itself, because a check constraint passes when its result is unknown and `length(btrim(NULL))` is
null, so the first version of this guard let a reason-free rejection straight through. The same
three-valued logic that made `pending` the right choice for `papers.outcome` appears here. An approve click has no
reason, so the old required column forced an empty string, which cannot be told apart from a reason
somebody forgot to write. That makes ten optional columns.

`domain_queries.is_active` and `deactivated_at` must agree. Nothing stopped an update writing only
the flag, which would lose the date a query switched itself off, and that date is the evidence
behind the rule.

Two more findings were not about the database. The tests passed only because the development
database already held the schema, so they now create it themselves and the second run is what
proves nothing changes. The `.env` file is now searched for in the current folder and every folder
above it, so the command works from anywhere inside the project, and the error names where it
looked.

Cost to change later: low. Each guard is one line, and dropping a check constraint needs no data
change.

---

## 2026-11-29: Every paper keeps a row and records its outcome

A rejected paper used to leave no row, so the next run found it, fetched it, and rejected it again.
Now every paper keeps a row, and `papers.outcome` records what happened to it. The point of the
column is one thing: a later run never repeats work already done.

The four checks are not equally final, so one rule for all of them would be wrong. Too old never
stops being true. A title mismatch means a different document was fetched. No readable full text can
change, because a paper can become open access later, and a dead link can come back.

The values are `pending`, `used`, `no_gap`, `unreadable`, `link_dead`, `too_old` and
`title_mismatch`. A check constraint allows no others. `used` gave at least one kept quote and
`no_gap` was readable and gave none. The first three in that sentence never change, and
`unreadable` and `link_dead` do.

`pending` is a value and not an empty box. In SQL, `NULL NOT IN (...)` is unknown rather than true,
so a query for the papers still worth retrying would silently miss every unjudged row, with no
error to notice. Null stays for a fact that does not apply, such as a date that has not arrived.
A step in a lifecycle gets a name.

A timeout is not a fact about the paper. The fetch adapter retries a timeout or a rate limit a few
times within seconds, and records nothing, because nothing has been learned. If every try fails,
the paper stays `pending` and the next run tries again, which is a fortnight. Only a real answer,
such as a 404 or a paywall, writes `unreadable` with `retry_after` ninety days ahead, pushed another
ninety each time a retry fails. There is no need to give up, because a retry is one free request.

`full_text_source` now accepts null, because a paper rejected on its year was never fetched and a
paywalled one has no readable source. That is a fact that does not apply, so null is right there.

A failed quote check still drops one quote only. The fault is in the extracted sentence, which the
model worded itself, and the paper has already proved it holds real gap sentences. A paper whose
every sentence fails is `no_gap`.

There are now nine optional columns. Rejected papers stay in `papers` rather than a twelfth table,
because the unique `source_id` is what makes the skip work and a second table would need the same
column to do the same job.

Cost to change later: low. The values are a check constraint, and ninety days is one number.

---

## 2026-11-29: Search words come from the OpenAlex topic list, and bad ones switch themselves off

A run needs search words for its problem domain. The owner is not a domain expert, and he will not
read a list of proposed queries for every domain. So no step in this design asks him to.

Where the words come from. When a domain is added, Fynd asks OpenAlex for the topics under that
field and keeps the top ones by works count. OpenAlex publishes that count, so the choice is a
number rather than a judgment. The names are a real taxonomy, so no model invents a subfield. A
model rewrites a topic name into better search words only if the raw name searches badly, which is
a later question and not part of this decision.

How a bad query leaves. Every query starts active. Each run adds to four counters on the query,
which are runs used, papers found, quotes kept and proposals made. After at least 3 runs and at
least 20 papers, a query whose quotes kept is still 0 sets `is_active` to false and records the
date. Twenty papers with no usable sentence is evidence about the words, not an unlucky fortnight.
The three numbers are starting values to tune once real runs exist.

The counters are the reason this is a table and not a `queries text[]` column on
`problem_domains`, because an array cannot hold an off switch or a count. That makes eleven tables.

The date window. A run asks each active query for open access papers published since the last
finished run for that domain. `discovery_runs` already records that. A crashed run must not move
the window, or the next run skips a fortnight of papers in silence.

Papers already stored. A run drops any `source_id` already in `papers` and reuses that paper's
stored quotes. A paper found for one domain can carry a gap sentence that fits another, because a
gap is often about the method and not the field.

Why Fynd does not work like a research agent. PaperQA2 takes a question and ScholarScout takes a
goal. Both answer one person on demand. A Fynd student has no idea yet, so there is no question to
type, and the catalog has to exist before the student arrives. The words therefore come from the
domain and the clock.

Cost to change later: low for the numbers, which are one update. Moving away from OpenAlex topics
is a day, because the queries are rows and the pipeline reads them through one query.

---

## 2026-11-29: A quote holds no summary until the paid step

`quotes.plain_summary` accepts null. A plain summary restates one quoted sentence and adds
nothing, so writing it needs only that sentence. It is still model work, and the cost rule says
nothing paid runs until a quote has passed all four free checks. A summary written at step 3 would
therefore pay for quotes that step 4 is about to drop.

The quote row is useful without it. Step 4 checks the sentence and step 5 merges gaps, and neither
reads a summary.

Requiring the column has a worse cost than an empty box. The run would have to hold every paper and
quote in memory through the checks and the merge, so a crash would lose papers it already fetched,
and `papers.source_id` being unique could then not stop the next run fetching them again.

The risk of an empty box is one thing only, which is an empty summary reaching a student. One guard
closes it. The publish path refuses a proposal whose cited quotes have no summary, so the proposal
stays queued instead. This is the same pattern as `judge_score`, with the guard at publish rather
than at insert.

There are now six optional columns, which are `reject_reason`, `published_at`,
`last_verified_at`, `discovery_runs.finished_at`, `quotes.paper_section` and
`quotes.plain_summary`.

Cost to change later: low. Adding the not-null rule later needs every empty summary filled in
first.

---

## 2026-11-28: The documentation is runbooks only

Fynd gets a handful of runbooks and nothing else. A runbook covers one procedure the owner performs
by hand.

The question each page must answer yes to: is this a procedure I run again, weeks apart, where a
wrong order spends money or changes the live site. Starting a discovery run passes. Recovering a
failed push passes. Explaining how the code works does not, because the code and this file already
carry it.

The shape copies the GitHub docs pages, for example
[changing a commit message](https://docs.github.com/en/pull-requests/how-tos/commit-changes/changing-a-commit-message).
What makes those pages easy is the fixed skeleton and not the writing. Every page holds, in this
order: a title that starts with a verb, one sentence naming who the page is for, prerequisites,
numbered steps, and one line on how to tell the procedure worked. One procedure per page.

There are no concept pages. `docs/CONTEXT.md` holds the words and this file holds the reasons, so a
concept page would create a second version that disagrees with one of them.

The pages live in `docs/how-to/` as plain markdown, so GitHub renders them today with no build.

Two readers, and they want the same thing. The owner returns to a step months later and needs the
exact order. The marker reads the repository and the documentation is part of the grade.

Cost to change later: low. The pages are markdown and the skeleton is a habit rather than a tool.

---

## 2026-11-28: The catalog pages are a Next.js static export

The three student pages are built by Next.js and exported as static files. Python stops writing
HTML. It exports the approved briefs as JSON, and the build reads that file.

The deciding reason is the output and not the components. A static export writes one real HTML file
per proposal, which loads with no JavaScript running. A shared proposal link therefore works on its
own, and a search engine can read the page. Plain React on Vite produces one file and routes in the
browser, so every proposal link then depends on a host rewrite rule and on JavaScript.

What this buys: components, file-based routing, and ordinary styling and customization. It also
gives the shortlist, the PDF export and the report button a place to grow.

What it costs: Node joins Python in the publish path, so the chain becomes export JSON, build, push.

One earlier promise changes. The entry below says only changed pages get rebuilt. A Next export
rebuilds the whole site instead. The reason that promise existed was speed, and a whole build at
sixty proposals takes seconds, so the promise is traded for one build step. Re-check it at a few
hundred proposals.

The student read does not change. The host still serves files only, and nothing of Fynd stays awake.

Cost to change later: about a day while the pages are simple, because the database holds the truth
and the pages are a copy.

---

## 2026-11-28: The quote keeps an optional section name, and Fynd stores no full text

`quotes.location` becomes `quotes.paper_section`, and it stays optional. It holds the heading the
sentence sits under, for example "Conclusion". The old name sounded exact. The new name says
plainly that it is a heading, so an empty box reads as "this format had no headings" and not as
missing data.

It cannot be required, because papers arrive in different shapes. An arXiv HTML page and a PMC XML
file carry real headings. A plain text dump of a PDF carries the words and no headings. Dropping a
true gap sentence over a missing heading is the wrong trade.

The pointer that always works is the sentence itself. Check 2 only passes a quote it found word for
word in the full text, so the review screen opens the paper link and searches for that exact
string. The paper link and the sentence together are enough to find it again in any format.

Fynd stores no full text. A character position would be more precise than a heading, but it only
means something against a stored copy of the text it was measured in. Storing one buys an exact
offset and a cheaper re-run. It costs database size, a licence question about keeping the text, and
a large column nothing ever serves to a student. Re-fetching the full text costs nothing, because
every source in the list is free.

There are still four optional columns, which are `reject_reason`, `published_at`,
`last_verified_at` and `discovery_runs.finished_at`, plus this one, so five in total.

Cost to change later: low. Adding a stored full text is one column on `papers` and a backfill that
re-fetches, which the sources allow.

---

## 2026-11-28: Two domain lists replace the single domains table

There are now ten tables, not nine. The one `domains` table becomes `problem_domains` and
`research_domains`, and each list holds the name, the active flag, and the date the name first
appeared. The name is the primary key, so a proposal stores the readable word.

A foreign key can ask one question only, which is whether a value sits in the table it points at.
With one list and a `kind` column, the answer for "computer vision" in a problem slot was yes,
because the name was on the list. The wrong half passed.

To block that with one list, each proposal has to store the word "problem" or "research" beside
the name, so the database can ask about the pair. That turns two columns into four and adds two
checks that only repeat what everyone already knows. Two lists block the wrong half for free,
because "computer vision" is not in `problem_domains`.

The pairing of a problem domain with a research domain lives on the proposal row. Any combination
is allowed, so agriculture with computer vision and agriculture with speech recognition both work,
and neither list knows the other exists. Nothing stores a list of allowed pairs.

Adding a value without a deploy works the same way, which is one insert. Collecting rejected names
under "other" also works the same way.

Cost to change later: low while the lists are small. Merging them back into one table is a
migration and a change to two foreign keys.

---

## 2026-11-28: The proposal's pile is worked out by the database

A proposal sits in one of three piles, which are rejected with a reason, waiting for the owner, and
live on the site. The diagram had no column for it, and the publish path says Neon records the
status.

A written `status` column can disagree with the dates beside it. Nothing stops a row that says
published from having no published date.

So `status` is a generated column. The database works it out from `reject_reason` and
`published_at`, and refuses to let anyone write it by hand. The review screen reads
`status = 'queued'` without knowing the rule, and the label can never contradict the dates. A check
constraint also stops a row being rejected and published at the same time.

A fourth pile later is one more line in that rule.

Cost to change later: low. The column holds no data of its own, so dropping it or changing the rule
loses nothing.

---

## 2026-11-28: A proposal row is written once, complete

The pipeline holds a proposal in memory through writing and scoring, and inserts it at step 9, the
routing step. It does not insert the proposal at step 7 and fill in the score later.

The second habit needs `judge_score` to accept null, because the box sits empty between the two
steps. It also leaves a half-finished proposal in the database forever if the run stops between
them, which the spec forbids.

So `judge_score` is required. That leaves four optional columns in `proposals`, not five, and
`quotes.location` is still open.

The test that settled it is worth reusing on every column. Name a real row that must exist with
that box empty, and if there is none, the box is required. Then ask which mistake is cheaper to
undo. Dropping a not-null rule later always works. Adding one later fails until every empty row is
found and fixed by hand.

Cost to change later: low. Dropping the rule is one line and no data changes.

---

## 2026-11-28: The judge is measured against a fixed exam, not a standing review

The owner grades twenty proposals by hand once. Those twenty, with his verdict beside each one,
are saved as a graded set and never graded again. After that, any change to the judge's prompt or
model is tested by scoring the same twenty and comparing the answers to his.

The switch to automatic publishing needs two numbers, because the two mistakes are not equal.
A proposal the judge rejected and the owner would have kept costs one idea. A proposal the judge
approved and the owner would have rejected reaches a student with a bad quote, and that is the
promise the product rests on. So the rule is: across the twenty, the judge approved nothing the
owner rejected, and matched him on at least seventeen.

After the switch there is no standing review. The owner reads only the proposals that score near
the cut line, which is where nearly every disagreement lives, and the report-a-problem button
(NFR2) returns anything else to the queue.

The existing graded set, `eval/golden/retrieval-set-2026-10-20.json`, does not replace this. Its
sixty entries grade how relevant a paper is to one topic, so it is an exam for step 1, the search
and the ranking, and it can be reused today. The judge scores a finished proposal, which nothing
has graded yet.

Neither reference project does any of this. PaperQA2 was measured once against human experts in
its paper and then relies on relevance cutoffs. ScholarScout trusts its own score. Neither can
report how often its scorer is right today.

Cost to change later: low. The exam is a file and a command.

---

## 2026-11-28: The category disappears, the problem domain is the browse unit

A category and a problem domain were the same idea twice, so the category is gone. The homepage
lists problem domains. A domain page holds that domain's proposals, with the research domain
buttons on it. The `category` column leaves `proposals`, and `discovery_runs.category` becomes
`discovery_runs.problem_domain`.

The reason is that nothing could tell the two apart. A homepage of three categories and a tag
called problem domain gave a student two names for one thing, and the pipeline would have had to
keep them in step forever.

What this costs: the browse list gets longer as domains are added, where three fixed categories
stayed short. That is the right trade, because the list only grows when a name has earned a row in
the `domains` table.

Sections 3, 4, 5 and 6 of the drawing are updated, and docs/PRD.md now says problem domain in all
nineteen places that said category.

Cost to change later: low now. After the site exists, every domain page URL changes, so decide it
before the first build.

---

## 2026-11-28: Two domains replace the technology filter

A proposal now carries two values from fixed lists: a problem domain, which is the field the
problem lives in, and a research domain, which is the discipline the project contributes to.
"Fraud detection in bank transactions using machine learning" is finance plus machine learning.

These come from the supervisor's marking guide, saved at
[docs/reference/project-marking-guide.md](../reference/project-marking-guide.md). A marker scores
the contribution to the problem domain and the contribution to the research domain separately, so
a student reading a Fynd row is already looking at their own chapter 1.

They also fix the complaint about the old list. An extra-technology list is nearly all machine
learning, which hides every software engineering, cyber security, networks and human-computer
interaction project. Splitting the two sides lets a student enter from the side they care about,
because one student says "I want to work in healthcare" and the next says "I want to learn machine
vision".

A filter needs a closed list, or the writer model invents a name and twenty proposals give twenty
words. So the values live in a `domains` table with a kind, a name, and an active flag. Step 7
picks one value of each kind, or writes "other" with the name it wanted. The owner reads the
"other" pile on the admin screen, and a name that appears three or four times earns a row in the
table. The list reaches about twenty by being earned.

No search box in the first version. A student with no idea does not know what to type. At about
twenty research domains the buttons stop fitting on a phone, and a search box over the lists earns
its place then.

Each proposal row on a domain page shows three things: the one-sentence problem statement, the two domain tags, and
how many papers state the same gap. That last number is the thing a chat model cannot give a
student, and it separates a real gap from one author's opinion.

A sketch of all this is an unsaved HTML page, kept out of the repository on purpose.

Settled on 4 December 2026: a category is not its own thing. It is the page you get when you
filter by one problem domain, which is why the glossary calls it a domain page and the database
holds `problem_domains` and `research_domains` and no table of categories. The word "category" is
retired, and the entry above keeps it only where it describes what a row shows.

Cost to change later: low now. After proposals exist, adding a domain value is one row plus a
backfill of the proposals that said "other".

---

## 2026-11-28: Drop "what it takes" from the proposal

The block is removed from the data model, the proposal record, and the proposal page. The product
requirements call it "objective signals", in FR and in the design-decision table.

The reason is that Fynd cannot stand behind it. "A public dataset exists" is a claim about the
outside world, and a dataset that exists is not a dataset with the variables this project needs.
A diabetic classification project has many datasets and only some of them carry the right columns.
Fynd publishes claims it can check, and this one it cannot check, so it does not publish it.

One loose end for the next session. The category page filter is "extra technology", which was one
of these facts. Dropping the block drops the filter unless extra technology survives on its own.
Decide that before the category page is built.

A second loose end: docs/PRD.md still lists objective signals in several places, so the product
requirements need an edit to match this decision.

Both loose ends are closed, checked on 4 December 2026. The filter question was answered by the
entry of 28 November, "Two domains replace the technology filter", and the words "extra
technology" appear nowhere in docs/PRD.md or docs/CONTEXT.md. "Objective signals" appears in
neither file either, and docs/agents/domain.md records the term as dropped.

Cost to change later: none now, because nothing is built. After the first proposals exist, adding
it back means a migration and a backfill of every stored row.

---

## 2026-11-27: "Objective signals" becomes "what it takes", and the screens are drawn

The column `objective_signals` is now `what_it_takes`, on the page and in the database. The old
name says nothing to a student. The new one asks the question the student is actually asking.
The product requirements keep the old name, and the glossary records both.

Section 6 of the drawing holds the four screens. Three are built ahead and read by students: the
homepage, a category page, and a proposal page. The fourth is the admin review screen, which runs
live on the laptop and is the only screen that writes.

The arrows are the paths: the homepage opens a category, a category opens a proposal, and a dashed
orange arrow runs from the admin screen to the proposal page, because an approval is what makes a
proposal appear there.

Cost to change later: the rename is one migration while no data exists. The screens are blocks,
not layouts, so moving a block costs nothing yet.

---

## 2026-11-27: The proposal record is the contract between the two halves

Section 5 of the drawing holds one agreed shape. The pipeline writes it and the catalog page reads
it, and neither side changes it alone.

This is the reference board's contract-first idea applied to Fynd. There is no API between the
pipeline and the pages here, because both are the same Python program, so the contract is the
record itself.

The section states four things. What a published proposal must hold, which is ten parts from the
title to the published date. Where each part comes from, which separates the facts taken from the
paper and the search services from the text the writer model produces. The rules a proposal passes
before it publishes, which are G1 to G4 from the product requirements, the judge score, and the
owner approval in version 1. And what is never allowed, for example an empty required field or a
quote with no paper link.

The reason to write the last column at all: a rule that only lives in the pipeline gets broken by
a page that renders a missing field as an empty space. Both sides read the same list.

Cost to change later: adding a part is cheap while there are few proposals, because every stored
proposal must gain the new part or the page must tolerate it missing. After a few hundred rows
this is a backfill job.

---

## 2026-11-27: The publish path, and why Neon is written first

Six steps run between the approve click and the student seeing the page. The drawing is section 4
of [system-design.excalidraw](../../system-design.excalidraw).

You click approve. Neon records the new status and your decision. The program works out which
pages changed, which is the proposal page, its category page, and the homepage. It builds those
pages as HTML files, pushes them to Cloudflare Pages, and the student sees the result about a
second later.

The order matters at step 2. The database is written before anything is built, because the
database is the source of truth and the pages are a copy of it. If the build or the push fails,
nothing is lost: run the build again from Neon and it produces the same files. A build that runs
twice gives the same result as a build that runs once, which is the property that makes a retry
safe.

The opposite order fails badly. Build first and the site can show a proposal that the database
still calls queued, and no retry fixes it, because the truth and the copy disagree.

Cost to change later: none. This is the order of calls in one function.

---

## 2026-11-27: Keys, required columns, and numbered sections

The data model now shows what the database enforces, not only what it holds.

PK marks the primary key, which is the column that identifies one row. FK marks a foreign key,
which is a column holding the id of a row in another table, and the database refuses a value that
points at nothing. `papers.source_id` is unique, so the same paper cannot enter twice. The link
table `proposal_quotes` has both of its columns as the key together, which stops the same quote
being attached to the same proposal twice.

Every column is required unless it says null ok. Five are optional, and each for a reason:
`judge_score` and `reject_reason` are empty until the proposal reaches scoring, `published_at` is
empty until it is published, `last_verified_at` is empty until the first re-check, and
`finished_at` is empty while a discovery run is still going.

The sections are numbered now, so the file reads top to bottom: 1 the system overview, 2 the four
checks, 3 the data model. New sections take the next number and sit below the last one.

Cost to change later: adding a key or a not-null rule after data exists needs a migration and a
clean-up of the rows that break it, which is why they are decided now.

---

## 2026-11-27: Column names, data types, and a glossary

Three names changed and every column now carries a type. The diagram is the third section of
[system-design.excalidraw](../../system-design.excalidraw).

The table `runs` became `discovery_runs`, because "run" alone says nothing. A discovery run is one
execution of the whole pipeline for one problem domain, from the paper search to the routing. The column
`run_id` follows it and becomes `discovery_run_id`.

The column "the difference" became `how_it_differs`, which is PRD line 198, the reason a proposal
is worth building when something similar exists.

Every column shows its type. An id is `text` and not an integer, because an integer id tells a
visitor how many proposals exist and lets them walk the whole catalog by counting. Money is
`numeric` and never a float. Dates are `timestamptz`, which stores the time zone.

Fynd now has a glossary at [docs/CONTEXT.md](../CONTEXT.md). Words like discovery run, gap, quote,
objective signals and read path are defined there in day-to-day language, and the glossary is the
place to add a word the first time a document or a column name needs it.

Cost to change later: renaming a column after the database exists needs a migration, which is why
the names are settled now and not during the build.

---

## 2026-11-27: The four checks, and what each failure drops

The four free checks run in this order: the paper date, the quote text, the paper title, the link.
The drawing is [system-design.excalidraw](../../system-design.excalidraw).

The order is by cost, cheapest first. The date check compares a field you already hold. The quote
check searches text you already fetched. The title check compares two strings. The link check is
last because it is the only one that makes a network call, so only quotes that already passed three
checks are worth a request.

A failure does not always drop the same thing, because one paper gives several gap quotes. A failed
date, title or link means the paper itself is unusable, so every quote from it goes. A failed quote
check drops that one quote, and the other quotes from the same paper continue.

Every drop saves its reason, which feeds the funnel numbers in the metrics table.

Cost to change later: low. This is one function in the pipeline, and the order is the order of the
calls inside it.

---

## 2026-11-27: The stack, and the shape of version 1

Fynd is a Python program on the laptop, a Neon Postgres database, and a folder of HTML files on a
free static host. Nothing of Fynd stays awake on the internet except those files.

The site language decided the rest. The owner picked Python, because this is an artificial
intelligence engineering project and the pipeline is Python already. A Python web server would then
have to stay awake, and the free tiers for that sleep and wake slowly, which breaks NFR4. So there
is no web server. The script writes the pages, and a static host serves them.

One Python program has two faces. One face is the discovery run, which is the nine numbered steps.
The other face is the admin review screen, which talks to Neon live. They sit in one frame because
they run on the same machine, they fail together, and they cost the same nothing.

Approval is the link between the two halves. An approval writes to Neon, rebuilds the pages that
changed, and pushes them to the host, which takes seconds.

Neon is the database because its free tier wakes itself after sitting idle. A Supabase project
pauses after a week with no use, and this database is idle most of the time. Postgres itself was
decided earlier, in the entry below.

Two costs this shape creates, and both are accepted. Keyword search (FR3) runs in the browser over
the loaded list, not in Postgres, because files cannot run a query. The report-a-problem button
(NFR2) needs one small hosted function, because files cannot receive a form.

The later step is now named. The same script moves into GitHub Actions on a schedule, which removes
the laptop and changes no logic. It stays the dashed box.

Cost to change later: the host is a day, because the pages are plain files. Moving to a real Python
server is bigger, about a week, and only worth it if the catalog needs live queries.

---

## 2026-11-27: The free checks run before the paid writing step

Open question B1 is closed. The four cheap checks move ahead of the model call, so the pipeline
order is now search, fetch, pull out gaps, reject bad links and missing quotes, merge gaps that
repeat, find what already exists, write the proposal, score, route.

The reason is that none of the four checks needs the proposal to exist. The link, the title, the
quote and the date are all facts about the paper. Running them after the writing step pays a model
to write about a quote that a free check then throws away.

The owner stated the rule in a wider form: standard error handling removes bad links and missing
quotes before any model call. That makes the order a rule and not a one-off, so a new paid step
added later also sits behind the checks.

Cost to change later: low, while this is still a diagram. Once the script exists, the move is a
reorder of function calls in one file.

---

## 2026-11-27: The board carries boxes and labels only

Every small note came off the board. The failure answers, the open questions and the left-out list
live in this file instead.

A crowded board is hard to read, and the owner wants to explain the design out loud rather than
read notes off the picture. The reasoning is not lost, because this file holds it.

Cost to change later: none.

---

## 2026-11-27: What a student sees when each frame fails

Step 6 of the method is answered for all four frames, and three of the four answers are the same.

| Frame | What the student sees when it is down |
|---|---|
| Site | The host's own error page. Nothing of ours is running, so we do not control the wording. |
| Data | The stored catalog pages, as normal. Only the admin pages break. |
| Pipeline | Nothing. The catalog stops growing and every existing page serves as before. |
| Outside Fynd | Nothing. Only the next run fails, because the student never calls these services. |

The reason three answers are the same is the read path. A read path is the set of frames a visitor's
request actually touches. The student request reaches the site frame and its stored pages, and stops
there. So only two frames can ever show a student an error, and the other two can fail for a week
without one visitor noticing.

This is also where the custom error message belongs. It cannot come from a site that is down. It
belongs on a page that breaks while the site is up, for example an admin page that cannot reach the
database.

The board now carries a "not in this diagram" list too, because a reader cannot tell a thing we
decided against from a thing we forgot.

Cost to change later: none. These are words on a board.

---

## 2026-11-27: Catalog pages get built ahead and rebuilt on approval

The open question on the board is closed. The catalog pages are built ahead of time, and the
approve click tells the host to rebuild the pages that changed at once.

The question behind it was how old a page can be before a student notices. The content changes a
few times a week, so the honest answer is hours. But the owner wants to see a new proposal live
the instant they approve it, on the public page and not only in the admin view.

Two designs give that instant. The first asks the database on every page view, like an online
banking balance, which is always right to the second and goes dark with the system behind it. The
second keeps stored pages and rebuilds one page on publish, like a news article, which appears in
about a second and keeps serving the old copy through an outage. The second one was chosen, because
it gives the same instant without tying the catalog to the database being awake.

What this buys, and it is the answer to step 6 of the method for the data frame: if the database is
down, the catalog still serves its stored pages. Only the admin pages break, and no new run can
write. That is where NFR9 comes from.

The admin pages stay live, which means they ask the database on every view. They have one reader
and they must show the newest state, so stored pages are wrong for them. That also closes open
question C1 from the journeys file: the two halves of the site are two different kinds of page.

Cost to change later: low. The rebuild-on-publish setting is one call from the pipeline to the
host, and swapping it for live queries touches the page files and nothing else.

---

## 2026-11-27: Review the first 20 proposals by hand, then automate

The owner reviews the first 20 published proposals by hand, and automatic publishing starts once
the judge agrees with the owner often enough.

The plan is still automatic publishing. The hand review is a measuring period and not the product.
Without it, nothing tells you whether the judge is any good, because nothing it accepts or rejects
is ever compared against a person.

The two reference projects both skip this. ScholarScout scores each idea from 1 to 10 and drops the
low ones. PaperQA2 drops evidence under a relevance cutoff. Neither keeps a review queue, so
neither can report how often its own scorer is right.

The stopping rule needs a number, and that number is still open. It is the agreement rate between
the judge and the owner in the metrics table.

Cost to change later: none. The switch is which status the pipeline writes at step 9.

---

## 2026-11-26: How the catalog grows, and what growth breaks

Growth adds no new boxes to the diagram. A discovery run adds rows to the proposals table, and
that is all. The architecture that holds 60 proposals holds 600.

Three things do break as the catalog grows, and each has a cheap answer.

A page that lists every proposal in a category gets long. The answer is pagination, and the
trigger is below in its own entry.

Rebuilding every page after every publish gets slower. The answer is to rebuild only the pages that
changed, which means the new proposal, its category, and the homepage. Every host on the shortlist
supports that.

Near-duplicate proposals pile up, because the same gap appears in new papers every year. Step 4 of
the pipeline already merges gaps that repeat inside one run. Across runs, step 4 has to compare a
new gap against the gaps already in the database, and not only against the ones found today. That
is a real design point for the pipeline frame.

One more thing follows from growth. New proposals go to the top of a category, so every proposal
needs a published date. Pagination then uses that date as its marker, instead of counting rows.
If a new row arrives between two page views, counting rows breaks.

Cost to change later: low. All of this is inside the pipeline script and the page queries.

---

## 2026-11-26: Pagination, and when to add it

Not in the first version. If any one problem domain passes about 50 proposals, add it then.

The launch target is 3 categories with about 20 proposals each. A list of 20 rows is a short page,
and a student scrolls it faster than they click through pages. Pagination on 20 rows adds code and
takes away the ability to use the browser find command on the whole list.

Corrected on 3 December 2026. The launch target is now one problem domain and four proposals, so
pagination is further away than this entry assumed. The reasoning not to build it holds, and the
trigger of about 50 proposals in one problem domain holds with it.

The trigger is the number above, not a date. The design note in the entry above says to page by
published date, so the work stays small at that point.

Cost to change later: half a day on the category page and its query.

---

## 2026-11-26: The diagram must show that scheduling comes later

The board now carries a dashed box that says the same script runs on a schedule later.

The concern was fair. A single box that says "a script on your laptop" reads as "this product is
not automated". That is wrong in two ways. It is the first version only, and FR14 puts scheduled
runs in the Later list of the product requirements. The student never sees the difference, because
the student reads the catalog and not the pipeline.

The rule behind the fix: a diagram of today that hides the planned tomorrow misleads its reader.
Draw the future as a dashed box, and date it.

Cost to change later: the move from a laptop script to a scheduled worker is one new host and no
new logic. The script keeps its shape.

---

## 2026-11-26: Why the admin pages exist

They exist to measure the judge, and the whole trust claim rests on that measurement.

The product promises that every published proposal has a real link, a real quote, and a real gap.
A model decides most of that. A model that quietly approves weak proposals breaks the promise, and
nothing else in the system catches it.

The admin pages do three jobs. The owner compares the quote against the real paper and approves,
edits, or rejects it with a reason. Those reasons become a labelled set that answers one number
from the metrics table, which is how often the judge agrees with the owner. The same pages show
pipeline health, which is runs, cost, and failures.

The honest limit: for the first 20 proposals, a terminal script does the same job. Once reviewing
becomes routine, and once the health numbers need a home, the pages earn their place.

Cost to change later: none. They are pages, and the data behind them exists anyway.

---

## 2026-11-26: No catalog-shaped reference exists yet

The references hold two projects, and neither one is a catalog.

gpt-researcher researches the open web on demand and writes a report. autoresearch is a training
loop. Both are pattern references, and both are recorded in the product requirements document.
[docs/references.md](../references.md) holds one more, which is the Kinde board for drawing style.

So nothing in the references answers the question "how does a browsable, verified catalog look".
That gap is worth filling before the build starts. Candidates to look at are Papers with Code,
Connected Papers, and Awesome lists on GitHub.

---

## 2026-11-26: Do we need a CDN?

No. Delete the word from the diagram.

A content delivery network is a set of servers around the world that hold copies of your files. Every
host on the shortlist for this project serves static files that way already. Vercel, Netlify,
Cloudflare Pages and GitHub Pages all do it, at no extra price and with no extra setting.

So a CDN is not a decision you make. It is a property of the host you pick. The method file says a
box earns its place by being a decision or a failure boundary, and this is neither.

The real decision hiding under the word stays open. It is whether the catalog pages get built ahead
of time at all, or whether the server asks the database on every page view. That one is now written
on the board as an open question.

Cost to change later: none. No code depends on the word.

---

## 2026-11-26: Three pipeline labels did not explain themselves

A label must say the action, the object, and the outcome. A reader with no context must understand
it. Three labels failed that test, and one of them hid a second box.

| Old label | New label | What it actually does |
|---|---|---|
| 4. Merge duplicates | 4. Merge gaps that repeat | Two papers often state the same gap. Without this step the catalog publishes two proposals that say the same thing. |
| 7. Hard checks, free | 7. Reject bad links, missing quotes | Four checks that cost nothing: the link opens, the title matches, the quote appears in the paper, and the paper is recent enough. |
| 8. Judge and route | 8. Score against the quality rules, and 9. Publish, queue, or reject | Scoring and routing are two separate actions, so they are now two boxes. |

The rule to keep: a label that needs the word "and" is usually two boxes in a trench coat. Step 8
had scoring and routing inside one box, which hid the fact that routing has three outcomes.

The word "free" left the label because the red border already carries the cost meaning. One idea,
one channel.

Cost to change later: none. These are words on a board.

---

## 2026-11-26: Postgres, not MySQL

Fynd uses Postgres.

One correction on the question first. Postgres is a SQL database. The real comparison is Postgres
against MySQL, and both speak SQL. The name for the other family is NoSQL, and that family holds
MongoDB, DynamoDB and Redis. Fynd needs none of them.

For the plain parts of this project, which are proposals, quotes, papers and owner decisions, the
two databases are equal. Nothing in the catalog needs a feature that only one of them has. So this
is a cheap decision, and the reasons below are small advantages rather than blockers.

Three things tip it to Postgres.

Keyword search over proposals is FR3. Postgres has text search built in, and it is good enough for a
few hundred rows. That saves adding a separate search service to the diagram. The MySQL equivalent
is weaker and harder to tune.

A proposal is a shape that is still changing, because the objective signals and the list of existing
solutions grow as the product grows. Postgres stores that in a JSONB column and indexes inside it.
JSONB is a JSON column that the database can search and index. MySQL stores JSON too, with less
useful indexing.

Clustering papers into topics is FR25, and that work produces embeddings. An embedding is a list of
numbers that stands for a piece of text. Postgres holds and searches those with the pgvector
extension. MySQL has no equal.

One practical reason sits beside the three. The free database tiers this project can actually use
are Postgres. Neon and Supabase both offer one.

Cost to change later: about a day. The schema is small, and the change touches the connection
setting, the migration files, and any query that uses a feature from the list above. Nothing in the
pipeline or the site depends on the database brand.

---

## 2026-11-25: Draw the overview frame first

The overview frame tells us how many detail frames the project needs. See
[method.md](./method.md).

---

## 2026-11-25: Three running pieces in the first version

A pipeline script on the laptop, a hosted site, and one database. No queue, and no second host.
Scheduled runs move the same script into a worker later. See [method.md](./method.md).
