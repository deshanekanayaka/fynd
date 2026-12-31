# Decisions and answers from the design sessions

Newest first. Each entry records the question, the answer, and what it costs to change later.

---

## 2026-12-31: No more grading sessions, and two of the owner's rules move into code

The owner will not grade another set of proposals. Issue 16 asked for twenty fresh hand-graded
ideas, and that is the end of that plan. The labels Fynd has are the eighteen graded on
26 December and every click the review screen records from now on, so the exam reads whatever
the `decisions` table holds rather than a set made on purpose.

The eighteen notes were read again, and they are four repeated rules rather than eighteen
opinions. A note often gives more than one reason, so these counts overlap. Five of the ten
rejections say the idea is real research but not software a student can build and show. Two say
the problem domain on the idea is wrong, and two of the kept ideas say the same thing without
it changing the verdict. Two say the gap is closed already, because common assistants now search
the web. One says the idea repeats an earlier one, which is issue 9.

Those rules were written into a draft judge of eight yes or no questions, five of which block.
It was run over the same eighteen on 31 December for £0.55. It agreed with the owner 12 times
and approved nothing the owner rejected, against the live prompt's 8 agreements with ten wrong
approvals. Five of the six losses tripped the question about claims, because the writer always
wrote a phrase such as "the paper stops there", which one quoted sentence can never support.
The rest tripped the field question on labels that are wrong, which is the owner's own complaint
and not a reason to kill an idea. One of the six also failed the question about the gap being
closed already, so the two causes do not account for every loss on their own.
Dropping the claims question to advisory scores 14 of 18 with no wrong approvals, and that
number is a fit and not a score, because the question was chosen by looking at the same
eighteen.

So two rules move out of the judge. The field label is already code, because the screen of
issue 66 drops a paper that is not about the field before the writer runs, so those eighteen
could not be produced today. The phrase is now code as well: the writer prompt forbids any
claim about the paper as a whole, and `checks.claims_about_the_whole_paper` rejects a draft
that still carries one, before the judge is paid to say the same thing. The pattern is narrow
on purpose. It requires the paper, its authors or the study as the subject, so "this project
stops at nothing" passes, and so does "the paper's sentence stops at naming them", which
attributes the words to the one sentence the writer was shown. The first wording of the pattern
also read "work" and "sentence" as subjects, and it rejected one of the eighteen the owner kept.
A wider pattern throws away a proposal that is fine, and that proposal has already been paid
for.

What the narrowed pattern costs on the old drafts. Seven of the eighteen still trip it, and two
of those seven are ideas the owner kept. Both of those two really do say what the whole paper
states, and one of them says it of a paper that in fact presents a decision support system, so
the check is right and the keep was about the idea rather than the sentence. The answer is a
writer that stops producing the phrase, and not a check that allows it.

One standing rule is bent here, and it is bent on purpose. docs/code-guide.md says no code
reads English to find out what a model said, and the precedent it cites checks a sentence against
the paper, which is a containment fact. This pattern reads the writer's own prose instead. The
reason it is allowed is that it decides nothing about a paper and invents nothing: it catches one
phrase Fynd itself asked for, and the real fix is the prompt that asked. If the check ever needs
a second pattern to keep up with the writer, that is the signal to delete it and let the judge
answer the question again.

The check reads the "how it differs" field only. Every measured instance appeared there, because
that is the field the old prompt told the writer to compare against the paper. A second field
would cost nothing to add and is not added until a draft puts the phrase somewhere else.

What is still open. The binary verdicts are not stored yet, because the column holds one score
and the proposal table would need a migration. The partial-input check of issue 16 has not been
run. The 18 stay development data, so no number here supports turning the review queue off,
which is issue 22.

Cost to change later: low for the prompt and the check, which are one sentence and one function.
Storing per-criterion verdicts is a migration and is not decided here.

---

## 2026-12-27 — The field word is not a requirement, and the site says only what was checked

Three things were settled in the review of the same day, after Codex and Claude read the running
code side by side.

**The field word stays out of the search.** Ticket 66 said to send `abs:energy AND ...` so arXiv
had to match the field's own word. That is wrong, and the same ticket proved it: its screening
prompt says a diabetes paper is healthcare whether or not it says the word, and a load
forecasting paper often never writes the word energy. A required word would hide exactly the
papers the screen exists to catch. The ticket now runs three query shapes, pools what they
return, and counts two kinds of error: off-topic papers that passed, and labelled papers no
query ever offered. A query cannot grade itself on the second one, which is why the pool is
needed.

**A relevance answer belongs to a paper, a field and a version of the field's sentence.** A paper
that is not about energy may be about healthcare. Storing one flag on the paper row would throw
that away, so the answer is stored with all three keys and reused only for an exact match.

**The site says only what was checked.** `web/app/layer-stack.tsx` told a reader that a paper
published in the last five years means the gap is still open, and the home page said Fynd finds
a real, unsolved problem. `NoSolutionSearch` returns an empty list on every run, so nothing in
the pipeline supports either sentence. Both were cut back to the three facts Fynd can prove: the
paper is recent, the quote was matched in the paper word for word, and the link opens. Issue 10
carries the note about when the site may say more.

**What the judge numbers actually are.** Recounted from `eval/golden/judge-verdicts-2026-12-26.json`.
The running prompt at a line of four agreed with the owner 8 times out of 18, and the shape of
those errors matters: 10 wrong approvals and 0 wrong rejections, which means the gate approved
every proposal it saw, including all ten the owner rejected. The experimental checklist at a
line of six agreed 13 times, with 1 wrong approval and 4 wrong rejections. Tightening traded one
error for the other, and it already loses half of the owner's keeps. That number is the risk in
making every binary criterion mandatory, and it is measured rather than argued.

Cost to change later is low for the site wording and moderate for the relevance table, which
wants its three keys from the first migration rather than a column added to `papers` later.

---

## 2026-12-27 — Two journeys and a trial of binary judgments

[Browse the system design](../diagrams/pipeline-review.html) or edit the
[Excalidraw board](../../system-design.excalidraw). Frame 1 is the overview. Read 1a–1c
for internal discovery and 5a–5c for the student journey. Each set separates today's
successful path, the proposed path and recovery. Frame 3 shows the database, 3a the
proposed additions and 4a the binary checks. The [ticket board](tickets.excalidraw)
compares options in R1–R4. The browser copy is a static snapshot.

Browsing reads an approved export. A field click costs nothing. Discovery is a separate owner
action today. A later visitor request needs an explicit start after the estimate. The same
checks apply to both. Store reusable field meanings with their versions and permitted abstracts
with the papers so pending work can resume. Neither belongs on the public page by default.

**What changes when we implement the open tickets**

- [66](https://github.com/deshanekanayaka/fynd/issues/66), 32, 33 and 31 — test a mandatory
  field word against concept queries on pooled results. Record a decision per paper, field and
  definition version. Recover missing context before asking. Track unexamined candidates
  separately. Give replacement phrases a fresh search window. Measure missed papers as well
  as wasted reads. The existing household energy ranking set answers a narrower question.
- [29](https://github.com/deshanekanayaka/fynd/issues/29) and 9 — start with neighbouring
  paragraphs, compare the other three inputs in R2, and keep context tied to the paper.
  Merge equivalent opportunities before drafting. Retain each source and recheck any new
  claim before adding it to a published idea.
- [10](https://github.com/deshanekanayaka/fynd/issues/10) and 46 — distinguish unsearched,
  failed, empty and matched results for each source. Save dated evidence for individual
  features. A link alone cannot establish a shortcoming. A draft can compare itself with
  the original paper while external evidence is missing. Hold it out of publication until
  the required comparison is supported.
- [16](https://github.com/deshanekanayaka/fynd/issues/16) and 22 — trial one yes/no answer
  for each independent criterion in 4a. Split compound questions into individual checks.
  Pass the judge the draft, exact quote, summary, context and dated comparisons. Code verifies
  dates, identities, links and quote positions. For each model judgment save the criterion,
  boolean, reason, evidence references and model and prompt versions. Code requires every
  mandatory check to pass. A missing result leaves the draft pending. A NO blocks that
  version. Recheck affected claims after a revision. Keep owner review during the trial.

The hypothesis is that binary answers make failures easier to explain. More mandatory checks
could also reject more good ideas. Compare both kinds of error on fresh owner labels. Keep
the 18 examples graded on 26 December as development data. The running prompt and threshold of four,
and the experimental checklist at six, are historical baselines for this trial. Neither score
is a binary result. The old score band in issue 22 has no role in the proposed routing.

Cost to change later is moderate. Preserve historic scores and add versioned verdicts before
changing the queue, publication checks, evaluation command or dashboards. No runtime change
is part of this design entry.

---

## 2026-12-27: Nobody but the owner grades anything, so the visitor labels go

FR35 asked a visitor watching a run to judge one sentence out of a paper: a real gap, too broad,
or not a gap. Every answer was to be stored in `sentence_labels` beside the model's own answer,
with nothing about the person. It was never built, and it is now cut.

Two reasons, and the first is simply true. Nobody but the owner grades anything on this project,
and no visitor was ever going to be asked. The second is that the labels only uniquely bought one
thing, which is training data for FR26, the tuned gap-finding model, and FR26 was cut on
5 December for the same kind of reason.

What survives covers the honest part. A reader on an idea page already answers whether the idea
looks right, and two of the six faults they can tick are "It does not match the paper" and "The
quoted sentence looks wrong". That is what a reader can truthfully say about a sentence without
being handed the pipeline's own job.

A second rule came out of the same conversation, and it is worth keeping. A grading widget on the
public product reads as a team still checking its own work. The grading desk with a tick per part
of an idea is a tool for the owner, and it stays off the site.

Cost to change later: low, and lower than it was. Nothing was built, the table never existed, and
`sentence_labels` leaves the data model drawing and the method document with it.

---

## 2026-12-26: The field a paper is about is read off the paper, not off the run

Fynd has two domains and they work in opposite directions, which nothing said out loud until the
eighteen ideas were graded. The problem domain is an input: you type `fynd discover energy`, the
three seed phrases of that field go to arXiv, and every idea the run writes is stamped energy. The
research domain is an output: arXiv gives every paper a code such as `cs.CL`, and `fynd.domains`
turns that code into one of thirteen readable names. One label is typed and never checked. The
other is derived and therefore checkable, which is why it is almost never wrong.

Restricting the search to computer science categories was weighed and refused. It is the obvious
move, because every reader of Fynd is a computer science student, and it is wrong: the owner's own
final-year project came from papers about diabetes that said the older methods were limited, and
on arXiv such a paper sits under `q-bio` or `stat`. A paper earns its place by stating a gap a
student could close with software, not by the shelf it sits on. A farming paper saying no automated
system exists is worth more here than a computer science paper saying it only tested fifteen nodes,
and Fynd published three of the second kind.

So the field check is about subject matter, and it runs before any money is spent. A list of words
per field was weighed and refused too, for a reason the owner gave plainly: he can write the list
for web development because he knows it, and he cannot write it for medicine or energy, so the
lists would be thin exactly where they are needed. A model reads the title and the abstract and
answers whether the paper is about the field. That is a paid call, but it sits before the two
expensive ones, and today eight ideas in eighteen were written off papers that should never have
been read.

Cost to change later: medium. It adds a fifth check and one paid call per paper, and the search URL
changes to make arXiv match the field word rather than rank on it. The ticket is issue 66.

---

## 2026-12-26: The judge is graded against eighteen hand-graded ideas, and the cut line moves to six

Three runs on 26 December put eighteen ideas in the queue, and the owner graded every one of them
by hand on a page built for it: keep or reject, a tick on each part of the idea that was read and
approved, and a note saying what was wrong with the parts that were not ticked. Eight keep, ten
reject. The set is `eval/golden/judge-verdicts-2026-12-26.json`, and it is the first real evidence
the judge has ever been measured against.

A middle verdict was weighed and refused. Four of the eight keeps carry a doubt in their note, for
example "even though I selected it's worth a student reading, I don't think this would help most
average students", so a three-way scale would fit the owner's thinking better. It stays two-way
because the judge publishes or rejects and nothing in between, and an exam has to measure the
decision the system actually makes. The doubt lives in the note.

The rubric now asks six questions before it scores. The old prompt asked for a feeling out of ten
against five goals, and a feeling kept a learning-curve survey, a graph-size study and a
prompting-versus-fine-tuning comparison. The owner's ten rejects fall into a handful of reasons, so
those reasons became yes-or-no questions: is the finished thing software somebody opens rather than
a study, does the sentence name something unsolved, is it still a real problem now that an
assistant with web search exists, could an ordinary student take it on without a second specialism,
can the data be got without special permission, and is it tied to this paper rather than attachable
to any paper at all. A no on the first, second, third or sixth caps the score at three. A no on the
fourth or fifth caps it at five.

The measurement, on the same eighteen ideas, for £0.467:

    the old prompt, line at 4      agreed with the owner on  8 of 18
    the checklist, line at 4       agreed on                10 of 18
    the checklist, line at 6       agreed on                13 of 18

The cut line moves from four to six, and that is three of the five points. The caps put a condemned
proposal at four or five, and the line sat at four, so everything the checklist quietly failed was
published anyway. A cap is worth nothing when the line is inside the capped band.

Five disagreements stand. One is a real one: a generic permission layer the checklist scored eight
and the owner called too general. On the other four the owner kept an idea his own note argues
against, and they were left exactly as graded, because an exam that is edited to agree with the
model measures nothing.

Cost to change later: low. The prompt is one constant in `src/fynd/models.py`, the line is another,
and the graded set is a file. What would be expensive is re-grading, so the eighteen verdicts are
stored with their notes rather than only their scores.

---

## 2026-12-26: No kept list, and the PDF is the browser's own print dialog

A keep button was built and then taken out on the same day. It held the ideas a reader liked under
one `localStorage` key, which is a store the origin owns, so two readers on one network already had
two separate lists and no account was needed. It worked. It was removed anyway.

The reason is that it did nothing a reader could not already do. A saved list earns its place when
it follows a reader to another device, and that needs accounts, which Fynd does not have and does
not want yet. Without them the list dies with the browser's next clear, and a browser bookmark and
the PDF export below already cover "I want this later". A feature a reader loses nothing by losing
is a feature to subtract.

The count of keeps was never collected either, and that part of the argument stands on its own. A
number is worth collecting when you can name the decision it changes and the action at a high count
and at a low one. The one decision a keep count could change is which research areas the pipeline
runs on next, and with four published ideas it cannot separate a good shelf from a thin one. The
yes on an idea's page, from the entry below, already carries the closest signal: a reader saying
the idea looks right.

What stayed is the PDF. "Save as PDF" calls `window.print()`, and a print stylesheet now drops the
bar, the buttons, the breadcrumb and the report, and writes the paper's address after its link,
because a printed link cannot be clicked. The browser writes the file, so there is no PDF library
in the page for a thing every browser already does.

A library was weighed for it and refused, and the measurement is the reason. The first print ran
to two pages with a third of every sheet blank. Measured at A4's content box, which is 718 by 1047
pixels at 96 dots per inch, one idea was 1937 pixels tall, or 1.85 pages. Three changes in the
stylesheet brought it to 1057 pixels, which is one page: sizes in points rather than the screen's
pixels, the reading column released from its 54-character measure once the card of facts moves
underneath, and `break-inside: avoid` on anything read as one piece. `@react-pdf/renderer`,
`pdfmake` and `jsPDF` with `html2canvas` were the alternatives. None of them would have put fewer
words on the page, and the last one photographs the page, which loses selectable text.

Three sheets were drawn and the third was chosen. The first put the facts at the foot and read
straight down one column. The second set the idea in two narrow columns under a heavy masthead,
which ended a third of the way up the sheet and read like a printed brief, but a list could split
across the column break. The third puts the five facts in a strip under the title and rules the
quoted sentence above and below, so a supervisor reads the field, the paper and the evidence in the
first third of the page. That is the one a student is holding when they ask for a meeting, which is
why it won.

The sheet carries the site's own world rather than a print reset. Ink and grey, one yellow that
only ever marks a quoted gap, one green that only ever means a check passed. The screen's blue and
purple field tints stay on the screen, because they exist to tell two filters apart and a sheet of
paper has no filters. The quoted sentence is the largest thing after the title, because the
sentence is what the idea rests on, and it is indented rather than barred. The six facts sit in a
two-column block under a hairline rule, because a row of them separated by middle dots wrapped
wherever the words ran out and left a line starting with a dot.

Two rules of the sheet are about the printer rather than the design. Chrome prints a background
colour only when the reader turns background graphics on, so the yellow highlighter is a ruled line
under the words instead of a fill. The paper's address starts its own line, because run on after
the title it broke mid word at the right edge and read as a typing mistake.

Cost to change later: low. The kept list is written down as a ticket parked behind accounts, and
nothing in the pages or the export has to move first.

---

## 2026-12-26: A reader answers one question, and the answer travels as a tagged message

The report-a-problem button of NFR2 is built, and three things about it were decided by
measurement rather than by argument.

It asks one question first. "Does this idea look right to you?" takes one click to answer, and
only the no opens the list of faults. A reader who agrees is done in one click, and the yes is
worth having: it is the only evidence that an idea was read and nobody objected.

The reader's words and Fynd's words are two columns of one table in
`web/app/report-problem.tsx`. A person reads "The subject area is wrong" and the report carries
`wrong-problem-domain`. Counting reports then needs no reading, and the sentences can be reworded
for a student without touching anything that counts them.

The report is a tagged Sentry message and not a Sentry feedback item. `captureFeedback` was tried
first and put nothing on the wire at all: five reports returned a thank you and reached nobody, and
the feedback inbox stayed at zero while the network showed no envelope. A message with
`report`, `idea` and `faults` tags arrived first time, which is the shape that ships.

What it stores. The answer, the ticked codes, anything typed, the idea's id and title, and the page
address. No name box, no email box, no screenshot and no session recording, which is the same
promise the 25 December entry on Sentry made. The privacy page changed in the same commit.

The cheer. A yes throws thirty-six paper squares down a box inside the card for a second and a
half, and `prefers-reduced-motion` turns it off. It is thirty lines of canvas rather than a
library, because a library for one animation is a dependency for one animation.

Cost to change later: low. Moving the reports into a table of our own is a new seam, and the codes
are already the column it would store.

---

## 2026-12-25: Sentry watches the browser only, and the privacy page says so

The pages are a static export, so nothing of Fynd runs on a server after the build. A
browser is therefore the only place a Fynd page throws, and `web/instrumentation-client.ts`
is the only Sentry file in the project. A `sentry.server.config.ts` and a
`sentry.edge.config.ts`, which the Sentry guide asks for, would start an SDK in a runtime
this project does not have.

Three defaults in that guide are turned off, and the reason is a promise already on the
site. The privacy page says Fynd builds no picture of a visitor. So session replay, which
records the screen, and the feedback widget both stay out, and `dataCollection.userInfo`
is false, which keeps the visitor's network address out of a report. Tracing stays on at
one page view in ten, because a page load time carries nothing that names a visitor.

The privacy page changed in the same commit, which is what that page promises: anything
the site starts sending appears there first.

The reporter starts only where `NEXT_PUBLIC_SENTRY_DSN` is set. A developer build and a
fork of this repository send nothing anywhere.

Cost to change later: low. Deleting the file and the two paragraphs removes it completely.
## 2026-12-25: A paper keeps arXiv's own name, and a shelf is what a student browses by

Reading the twelve rows of `src/fynd/domains.py` against arXiv's published taxonomy found a wrong
one. arXiv calls `stat.AP` "Applications" and `stat.ME` "Methodology", which are catch-all
statistics categories, and Fynd printed both as "time series and forecasting". A paper on clinical
trial design would have reached a student under a name about time. Two smaller stretches came with
it: `cs.CR` is "Cryptography and Security" and Fynd says "security and privacy", and `cs.NE` is
"Neural and Evolutionary Computing" and Fynd says "machine learning".

The root cause is that one field did two jobs. A rename has to be exact, and a browsing word has to
be familiar, and no single string is both. So the two jobs separate.

The label is the paper's own category and arXiv's own words for it, stored and never reworded. The
shelf is the familiar word a student browses by. A code sits on a shelf on purpose, and the reason
is written in the table beside it, so a grouping is a decision and not a translation. The idea page
shows the shelf as the heading and the label under it in small text, which means the shelf can never
hide what the paper really is.

The test for each one is short. A shelf is allowed when a final-year student has heard the word. A
rename is allowed only when a researcher in that field would agree the two names pick out the same
papers. `stat.AP` and `stat.ME` pass neither, so they land on `other`, where the page still says
Applications and Methodology.

What changes. "time series and forecasting" leaves the list, because only `eess.SP` was near it, and
that code becomes its own shelf, "signal processing". `cs.NE` stays on the machine learning shelf and
`eess.IV` stays on the computer vision shelf, both as written groupings: the first because a student
says machine learning, the second because a student hunting vision wants medical images too, which
is the 14 December reason kept rather than dropped.

Nothing already written moves. Every proposal in the database carries "natural language processing",
which the new rule keeps, so this is a change to a lookup table and to what the page prints.

The 14 December entry is corrected here on one point. It says `stat.AP` maps to `other`, and the
table it shipped with, in the same commit `25651cd`, mapped it to "time series and forecasting". The
entry was right and the code was wrong.

The work is issue 50.

Cost to change later: low. The label is already a stored column, the shelf is a table in one file,
and the page prints both.

---

## 2026-12-25: The exported catalog goes in the repository, so a push deploys the site

The entry above pushes a folder the laptop built. That shape rules out the two things Vercel is
worth having: a build for every push to the main branch, and a copy of the whole site for every
pull request. Both read the repository, and `web/data/site.json` was not in it.

So the file is in the repository from today. `fynd export` writes it, the owner commits it, and
the push is the deploy. The 28 November rule does not move: the build still reads one file and
asks no database.

What it buys. A reviewer of a pull request opens the site that pull request makes. A deploy needs
no laptop, which is the step that has to go before the pipeline moves into GitHub Actions.

What it costs. The catalog is now generated data under version control, so a run that publishes
four ideas ends in a commit. The history carries every past catalog, which is a record and a
weight at the same time. The file is 6.6 kB for four ideas, so a thousand ideas is under two
megabytes.

What stays true. The laptop can still push a folder it built, which is the runbook above, and
that is the way back if the connection to GitHub is ever the thing that is broken.

Cost to change later: low. Putting the file back out of the repository is one line in
`web/.gitignore` and one deploy run by hand.

---

## 2026-12-25: The catalog is hosted on Vercel, and the laptop pushes a folder it already built

Issue 14 asks for the first public address. The host was never named. Three were weighed, and
every one of them is free and serves files from servers around the world.

GitHub Pages costs nothing to set up, because the repository is already on GitHub and the
command line tool is already signed in. It cannot run the one small function that the report
button of issue 17 needs, so that piece would live on a second host.

Cloudflare Pages is the host written on the board in sections 1 and 8. It runs that function
too. It costs one more account, one more secret, and a tool nothing else in the project uses.

Vercel was chosen. The owner picked it for the pull request preview address, which is a copy
of the whole site per branch, and for the review tool that reads a pull request. It runs the
report function as well.

What it costs: Vercel is the one host that hides a missing slash on the end of an address by
rewriting the request. The 24 December entry records that this is what hid every broken link.
The site turns `trailingSlash` on, so the folder still works on a plain server, and that is
the thing to keep true.

The push is the folder the laptop built, and not a build on Vercel. The Vercel GitHub
connection builds from the repository, and `web/data/site.json` is not in the repository,
so that build has no ideas to show. The same split is the 30 November rule that build turns
rows into files and deploy moves files. The preview address per pull request arrives on the
day the site data has a home in the repository.

The push is safe to run twice. The whole folder goes up every time, and the host keeps the
last upload, so a push that fails halfway leaves the old site serving.

Sections 1, 4 and 8 of the board named Cloudflare Pages, and now name Vercel.

The steps are in [docs/how-to/deploy-the-catalog.md](../how-to/deploy-the-catalog.md).

Cost to change later: one day, which is the figure the 27 November stack entry already gives.
The pages are files, the runbook is one page, and nothing in Python knows the host.

---

## 2026-12-24: Every page address ends in a slash, and a page is a folder with an index file

The build writes `out/domains/agriculture/index.html`, and the links on the pages point at
`/domains/agriculture/`. Issue 19 expected `out/domains/agriculture.html` instead.

The reason is that the two have to agree. Next writes `domains/agriculture.html` by default, but the
link it puts on the homepage still asks for `/domains/agriculture`, with no `.html` on the end.
Vercel hides that by rewriting the address, and nothing else does. Measured on 24 December against
`python3 -m http.server`, serving the built folder as it is: `/domains/agriculture` answered 301 and
then 404, so every link in the site was broken. With `trailingSlash` turned on, all four addresses
answered 200.

What this buys: the built folder works on any host that serves files, and on a plain folder server
on a laptop. The 28 November decision asks for a shared link that works on its own, and a link that
only works on one host is not that.

What it costs: an address ends in a slash, which is one character longer, and the file names in
issue 19 are wrong by one level.

One promise of issue 19 is still not kept. Opening the built folder straight off the file system,
with no server at all, does not work, because the links are absolute and start with a slash. Any
static server fixes it, and no setting in Next writes relative links.

Cost to change later: one line in `web/next.config.mjs`, plus whatever already links to an address.

---

## 2026-12-24: The export refuses an unsummarized quote rather than leaving it out

Issue 19 says the export leaves out an idea whose quote has no plain summary. It raises
`PublishRefused` instead, and writes nothing.

A silent drop hides the fault. An idea that was published and then disappears from the site looks
the same as an idea that was never published, so nobody would go looking for the cause. The refusal
names the idea and stops, which is the same rule `publish` already follows.

The pages check the same thing a second time, in `web/lib/site.ts`, because the JSON file can also
be written by hand.

Cost to change later: low. It is one guard in `fynd.publish.read_site`.

---

## 2026-12-14: The research domain is the paper's own arXiv label, mapped to a readable name

Issue 11 asks the writer to pick the research domain from a list Fynd holds. Two things were wrong
with that. The `research_domains` table is created by migration 001 and filled by nothing, so the
list the writer picks from does not exist. And the 29 November entry already settled the rule for
names of this kind: they come from a real taxonomy, so no model invents a subfield.

So the research domain is not a model's answer. Every paper on arXiv carries one primary category,
chosen by its own author at upload time, for example `cs.CV`. The pipeline copies that category onto
the paper row word for word. A mapping in code turns it into the readable name that goes on the
proposal, and a category the mapping does not hold becomes `other`.

Measured on 14 December against the real adapter. The nine seed queries went through
`src/fynd/arxiv.py` with `since_year` 2021, and arXiv returned 225 papers. Every one carried a
primary category, so coverage is complete. They spread over 33 distinct categories, and five of them
hold 155 of the 225 papers, which is 69 percent: `cs.LG` 58, `cs.CL` 37, `cs.CV` 28, `stat.AP` 18
and `cs.IR` 14.

The label tracks the research angle each query was written for. The clinical notes query returned
`cs.IR` 10 and `cs.CL` 9, which is retrieval and language. Both crop disease queries returned
`cs.CV` 9. The load forecasting query returned `stat.AP` 10 and `cs.LG` 7.

Why the free label beats a paid one. It costs nothing, it gives the same answer every time, it has
no prompt to version, and it cannot invent a name. A model's mistake would reach a page, where a
mistake in the mapping is one row of code.

The model keeps one job here, which is the exam. On a sample of about thirty papers, a model labels
the same papers and the two answers are scored against each other with accuracy, a confusion matrix
and Cohen's kappa, which is agreement above what chance alone gives. arXiv's label is a free
reference label, so the measurement needs nobody to annotate anything. The exam is sat once, before
launch, and the model's answers are then thrown away.

Live, no row is checked again. Two free counters stand in for it: how often the mapping meets a
category it does not hold, and what share of proposals carry `other`. When either climbs, the exam
is sat again on a fresh sample. The trigger is the evidence and not a calendar.

What this is known to get wrong. The category describes the paper and not the project a student
would build, so a `cs.LG` paper can yield a project that is really an evaluation build. Names such
as `stat.AP` and `q-bio.QM` are real categories and mean nothing to a student, which is why they map
to `other` rather than onto a page. The label also exists only while every paper comes from arXiv,
and a later source with no taxonomy of its own would need this question asked again.

Two guards the review added, and both are about paying twice. A paid call that
fails after the provider charged for it still writes its `model_calls` row, so
a refusal or a cut-off answer cannot leave the monthly cap short. And a run asks
for the research domain names before the first paid call, because `fynd migrate`
writes the column and `fynd seed` writes the names, and a database with only the
first would fail on the foreign key at step 9, after the writer and the summary
had already been charged for.

The twelve readable names are settled, and so is the problem domain. A run started on `energy`
stamps `energy`, because the run's own domain is a fact the code knows. A query that keeps returning
papers from another field is then a bad query for the off switch of #31 to retire, rather than a
label for a model to overrule.

One thing this entry does not settle. Nothing has sat the exam yet, so "the label is mostly right"
is still a reading of the counts above and not a measured number. That is #41.

Cost to change later: low, and that is the point of storing the raw category. A change of mind about
one readable name is one statement over existing rows, with no model call and nothing re-run.
Throwing the raw category away and keeping only the mapped name would make the same change a paid
re-read of every proposal.

---

## 2026-12-12: The writer's retrieval reads one paper, and the whole paper still goes to the gap step

Two questions came out of walking through retrieval against this project's own data, and both are
about which pile of text a step searches.

The writer's retrieval of #29 searches one paper, which is the paper the gap sentence came from, and
not every paper Fynd has read. The ticket did not say, and the difference matters: a search across
every stored paper would hand the writer a paragraph from somebody else's paper, and the proposal
would then differ from the paper it cites. That is the failure the title check of #8 exists for, and
it would arrive by a second route. The cost of the narrow choice is that a paper stating the same
gap cannot contribute a paragraph, and the answer to that is #9, which merges the gaps and cites
both papers properly, rather than a retrieval that quietly crosses papers.

The gap step keeps sending the whole paper in one call, and the reason is now sharper than the
10 December entry put it. A larger context window is capacity and not attention: the published
finding is that a model attends least to the middle of a long context, so a bigger window does not
make a filtered paper and a whole paper equivalent. For the gap step, whole is still right, because
nothing knows in advance which section states the gap. For the writer, a few paragraphs is right,
because the sentence it is writing about is already known. The same paper, two steps, two answers.

One shape is ruled out rather than deferred: several papers in one call. Fynd's whole promise is
that a quote belongs to a named paper, and a model holding five papers at once will credit one
paper's limitation to another. No context window fixes that, and the quote check would not catch it,
because the sentence really is in one of the papers in the call.

What is still unmeasured is the 10 December loose end, which is the same five papers through the gap
step whole and filtered, comparing the sentences kept.

Cost to change later: low for the scoping, which is one query in #29 and a sentence in the ticket.
The gap step needs no change at all.

---

## 2026-12-11: A paper is quoted before it is used, and the title check reads the paper's own words

Issue 8 built the four free checks. Three questions came out of building them, and the drawing is
section 2 of [system-design.excalidraw](../../system-design.excalidraw).

The first question is what label a paper carries once a sentence of it has passed all four checks.
The ticket said `used`. That would have been wrong, and the reason is the two stops of 6 December. A
run ends at four proposals or at the month's cap, so a paper can pass every check and sit there for
weeks before any proposal cites it. `used` is a settled outcome, every later run skips a settled
paper, and the sentences that paper had already been paid for would never be read again. So
migration 006 adds `quoted`, which says the first fact on its own: this paper gave at least one
sentence a reader can find. It is not settled, so the next run picks the paper up, finds the stored
sentences through `stored_gaps`, and writes the proposal without paying to read the paper again. The
route step still writes `used`, and `used` now means one thing only, which is that a proposal cites
this paper.

The alternative was to delete `used` and work it out from `proposal_quotes`, which would have left
six labels instead of eight. It was rejected because the skip test in the search step then becomes a
join in the busiest query of the run, and because `papers.outcome` is read by the fetch rate query
as well. Six of the eight labels are facts no later query can recover, and splitting one overloaded
label is cheaper than making a stored fact into a question.

The second question is which two strings the title check compares. The paper has no title field
coming back from the fetch, and the check runs third, so it cannot ask a service anything. It
compares the title the search service recorded against the words of the paper that was read, using
`fynd.fulltext.plain_words`, which is the same function that already refuses a wrong work from
OpenAlex. One function for both, so the fetch and the check can never disagree about what two
titles matching means. The cost is a paper skipped whose title the two sources spell differently,
and the number to measure is how often the PDF route fails this check, because a PDF carries a
title broken across lines where the HTML rendering does not.

The third question is what check 2 is for, now that step 3 refuses to store a sentence it cannot
find. On the path that read the paper there is nothing left for check 2 to drop, and on the reuse
path the paper's words are not in memory at all, so it cannot run. It stays in the step because the
rule the step keeps is that nothing paid runs on a sentence no check has seen, and because the
function is the one the re-check of NFR3 will call. Re-reading a stored sentence against a fresh
copy of the paper is that re-check and not this step.

Two smaller things. A link that answered nothing is not a dead link: `HttpLinkCheck.opens` returns
None for a timeout or a refused connection, the paper keeps `pending`, and the next run asks again.
That is the same split the fetch step of issue 6 makes between `unreadable` and `unreachable`. And
the date check uses the five year window rather than this run's search window, because a second run
in a domain asks the service only for what is new, and the age of a paper is a fact about the paper.

A review of the first version of this step found four faults, and all four are fixed. Each one is
worth writing down, because three of them would have thrown real papers away for good.

The date check now runs before the fetch and not inside step 4. It was below the paid call that
finds gap sentences, so a paper six years old was fetched and paid for and then dropped by a check
that needs only its year. The order of the four is still their cost, and the cheapest one belongs
first in truth and not only on the drawing.

The title check compares letters and not words. A parsed PDF breaks a title across a line with a
hyphen and carries a ligature where the author typed two letters, so a word by word comparison
failed on papers that were the right ones, and `title_mismatch` never gets a retry. The rule is
`fynd.quotes.bare_letters`, which drops every space and mark and compares what is left. What that
costs is that a title which is the opening of a longer title now matches it, and that is the cheap
direction: a paper wrongly kept still faces the quote check and the judge, and a paper wrongly
dropped is gone.

The PubMed Central route did not carry the paper's title at all. It read the abstract and the body,
and the title sits in the front matter, so every paper read by that route would have failed the
title check. The route now puts the title in as the paper's first part, which is what the two PDF
routes and the arXiv page already did. The rule behind it: a route has to hand back the paper's own
title, because that is the one part of a paper that says which paper it is.

The `no_gap` verdict waits for the title check. It used to sit between checks 2 and 3, so the
wrong document, which yields no gap sentence about this paper, settled the real paper as `no_gap`
and no later run would read it again.

And one more about the link. Only 404 and 410 mean a page is gone. A publisher that answers 403 to
a scripted request, 405 because it refuses a HEAD, or 429 because a run asked about twenty papers
in a row, has said nothing about the paper, so the answer is None and the paper stays `pending`.
The statuses now live in `fynd.web`, where the fetch reads the same pair.

Cost to change later: low. The eighth label is a check constraint and one line in
`SETTLED_OUTCOMES`. The order of the checks is the order of the calls in one place in the pipeline.

---

## 2026-12-11: The ten pound cap is a check and not a comment

Issue 4 shipped the `model_calls` row, the cost in pounds and the rule that the cap sums across
the calendar month and across runs. It did not ship the check. Until today the code kept the
receipts and never added them up, so the three `capped` flags in the pipeline were the paper limit
and the proposal limit, and the money cap existed only in a comment.

What exists now. `spent_this_month` sums `cost_gbp` over `model_calls` where `called_at` is in this
calendar month, which is across runs and not within one. `monthly_cap_gbp` reads
`FYND_MONTHLY_CAP_GBP` and falls back to ten pounds, which is the configuration value the ticket
asked for. The pipeline reads the sum before the gap call of each paper, and a run that finds the
month already spent stops and writes `capped_by_money` on its `discovery_runs` row. The run summary
carries `spent_this_month_gbp`, and `fynd spend` prints the total against the cap.

Checked before the call and not after it, because a call that was made is already paid for. The
sum rides on the bookkeeping connection, so a run whose work was rolled back still counts: it
spent the money whatever happened to its rows.

What this still does not do. The three later paid steps, which are the writer, the summary and the
judge, make no check of their own, because they are stubs today. Each one adds the same two lines
when its ticket builds it. The cap also governs only runs the owner starts, because a visitor's run
spends a visitor's own key, which is the 3 December rule.

Cost to change later: none. The sum is one query and the check is two lines.

---

## 2026-12-10: The gap step reads whole sections, and a quote records who made it

Issue #7 asked for chunking: split the paper, score each chunk against the fixed gap question, and
send only the top chunks to the model. The measurement of 3 December did none of that. It passed
the whole 5,445 word paper to `claude-haiku-4-5` in one call for $0.017 and got nine real gap
sentences. The ticket described work the measurement never needed.

Why chunking buys nothing here. Retrieval exists to choose which text to send when the text is
bigger than one request can hold. This step has no such problem. Papers run 5,000 to 10,000 words
and review articles 6,000 to 12,000, so the longest paper is about 16,000 tokens, and
`claude-haiku-4-5` holds 200,000. Scoring chunks and keeping the best few can also rank the real
gap sentence out of the call, so it trades perfect recall for a cost that is already a cent.

What replaces it, and what the filter is worth. Section filtering keeps the abstract, the
introduction, the discussion, the limitations, the conclusion and the future work, and drops the
method and the results. Choosing by heading name needs no embedding and no model, so it is free,
and it drops about half the body. That half is roughly 5,000 tokens, which is half a cent at
`claude-haiku-4-5` input prices, so cost is not a reason to do it. What is left is a quality claim,
that fewer result tables mean fewer distractions, and nobody has measured it. So the step sends the
whole paper, and the filter becomes an experiment: the same five papers run both ways, comparing
the gap sentences kept. A gap stated inside the results is then never lost, which is the cost the
filter would have charged. The abstract earns its place in that keep list because it is about 200
words and it often states the gap in one line.

The sections are still carried, because they pay for themselves twice. The step that chunks a paper
for the writer needs the same split. And `quotes.paper_section` is worked out from the position the
sentence was found at, because the code knows where every section starts and ends, so the section
stops being a claim the model made and becomes a fact. The model is no longer asked to name it at
all. A paper with no headings, which a PDF often is, stores an empty section instead.

The name for the technique. Section filtering is structure-aware splitting, also called recursive
splitting: the document's own headings decide where a piece begins and ends. No fixed window and no
embedding is involved. Issue #7 uses the split to name the
section a sentence came from. Issue #11 uses the same split to build the chunks it embeds. It falls back to a fixed window of about 1,000
characters with 150 of overlap where a source carries no headings, as the 5 December entry says.

Three other techniques were weighed and rejected for this step. Fixed size with overlap cuts
sentences in half, and this step stores whole sentences. Semantic chunking pays for one embedding
per sentence to find the topic shifts that the headings already mark. Proposition based chunking
sends the whole paper through a model at indexing time, which is the cost this step exists to
avoid.

Nothing is lost for this step, because the model copies a sentence and does not weigh it. A gap
sentence carries its own meaning: "generalisation to unseen field conditions remains unexplored"
says the same with or without the results table above it. The surrounding context is needed one
step later, by the writer of #11, and the 5 December entry already gives that step the paragraphs
around the sentence. Retrieval keeps a real job in Fynd, and this is not it.

The baseline that measures it. A cue phrase matcher over sentences, looking for "future work",
"remains unclear" and "has not been explored", costs nothing and runs in milliseconds. It is the
number the paid call has to beat. It is a measurement and not a feature, so it stays out of the
ticket and its result lands here.

Two columns go on `quotes` now, because neither can be filled in later.

`prompt_version` and `model`. The prompt that ran returned nine quotes on that paper. The day it
narrows to self-stated limitations only, it returns fewer. With no prompt name on the row, a table
of 180 quotes cannot be split into before and after, so "the new prompt is better" stays a
feeling. With both columns, the comparison is one query. This history cannot be reconstructed at
any price once the prompt changes.

`char_start` and the name of the cached copy the sentence was read from. NFR3 re-checks a published
proposal forever, because its whole claim is that this sentence sits in that paper at that link.
arXiv serves a v2, a journal moves a DOI, a university tidies its repository copy. Without the
position, a re-check that fails cannot say which of those happened, so a dead proposal and an
edited paper look the same. This is separate from `papers.retry_after`, which retries a paper
nobody could read and runs before anything is published.

`quotes.plain_summary` stays empty in #7 and #11 fills it, which is what the 29 November entry
already decided and what the prototype already does as its own cheap call. #8 never mentioned it,
so it had no owner until now.

Cost to change later: low for the sections, which are one branch and a fallback. The two column
pairs are a migration, and that is the reason they go in now rather than after the first hundred
quotes exist.

---

## 2026-12-09: The first public URL comes before the depth tickets

The tickets were being built in number order, which is the order they were written in, and that
order reaches a public page last. From today the order is the thinnest slice a stranger can open,
and the milestone "Public launch, four proposals on a real URL" holds exactly that slice:

| Order | Ticket | What it adds to the page |
|---|---|---|
| 1 | #7 gap sentences into quotes | A real sentence from a real paper |
| 2 | #8 the four free checks | A reason to believe the sentence |
| 3 | #11 write the proposal, and the domains table | A proposal a student can read |
| 4 | #12 judge scoring and routing | A score, and three piles |
| 5 | #19 the Next.js front end and the JSON export | The builder that turns rows into files |
| 6 | #13 the catalog pages | The three pages: home, domain, proposal |
| 7 | #14 push to the host | A URL that is not on the laptop |
| 8 | #17 student extras, the PDF export only | What the student takes to the supervisor |

Nothing is deleted or reduced. Every other ticket keeps its body and its design, and comes after
the URL exists. The deferred work is #9, #10, #16, #18, #20, #22, #26, #27, #29, #30, #31, #32 and
#33.

Why this way round. The project is a portfolio piece, so the thing an employer opens has to exist
before the thing an employer never sees is perfect. A pipeline with no page is unreadable from the
outside, whatever its quality. Shipping the slice also tests the two seams that have never run
against anything real, which are the host and the pages, and those are the two most likely to
change the shape of a row.

What the first public version does without, and what the page says instead. #10 is the one a
reader notices: a proposal page says what already exists for this gap, and until #10 is built that
list is empty. The proposal page already allows that case and says so in a line, which is honest
and is the same line it shows for a gap nobody has attacked yet. The other absences are invisible
to a student: no replay, no merged duplicates, no ranking by meaning, and no automatic publish.

Publishing is by hand until #16. #12 already leaves every proposal queued, and `publish` is already
a command, so the owner runs it. The judge exam and the switch of #22 are what remove the hand, and
they are worth more after there are real proposals to grade than before.

A "coming soon" line is allowed, once, and only for work that is already a ticket. The catalog
pages may carry one short line naming what the project is building next, for example the catalog as
an MCP server, which is #30. It links to the ticket. A banner for anything with no ticket behind it
is a promise with nothing behind it, which is the same rule as publishing only what can be checked.

Cost to change later: none. This is the order of work, not a change to any ticket. Every deferred
ticket keeps its happy path, its rules and its done-when.

---

## 2026-12-08: A fourth route, one OpenAlex question for two of them, and pdfminer.six for the PDF

The three routes of issue 6 now exist, and a fourth one joins them. They are tried in order:
arXiv's HTML rendering, then PubMed Central XML, then arXiv's own PDF, then the free copy OpenAlex
names.

The fourth route is not in the ticket, and it is the one the measurement called for. Every paper in
the catalog was found on arXiv, and arXiv holds a PDF of every paper it has, so a paper too old for
the HTML rendering always has a copy one address away. The three routes in the ticket are
written for a paper from any search service, and two of them ask another service first. This one
asks nobody. It is tried third, after the two routes whose words carry headings, and before the
repository copy, which is the only route that is not sure which document it is reading.

The order of the routes is the order the ticket set, but the order of the calls is not. A paper in
the catalog was found on arXiv, so it carries an arXiv id, and PubMed Central is not asked by that
id. OpenAlex is asked by title, and one answer carries both the PubMed Central id and the best free
copy. So the OpenAlex question is asked first, once per paper, and kept on disk for a week, and
both routes that need it read that one answer. PubMed Central still goes before the repository
copy, because its XML carries real headings and a PDF does not.

A title search answers with the closest paper it holds, which is not always the paper asked for. So
a work whose title words are not this paper's title words is refused. The cost of the check is a
paper skipped whose title was recorded differently in the two services. The cost of leaving it out
is a proposal that quotes another author's paper, which is worse.

The PDF parser is pdfminer.six, and not GROBID, which R1 of docs/PRD.md named as an example. GROBID
is a Java service that would have to run beside Fynd and be deployed with it, and the free host of
the 3 December entry runs one small process. pdfminer.six is one Python package, it runs in the
process that is already there, and no model reads a document either way.

What that costs is structure. GROBID answers with the sections of a paper and pdfminer.six answers
with the words in reading order and no headings. The 28 November entry already allows this, because
`quotes.paper_section` is optional for exactly this reason. If the share of papers read by the PDF
route grows large and the missing heading starts to matter, a GROBID route is one more class.

The free copy route is the one to watch. Measured on 8 December against agriculture papers, one
of the three copies OpenAlex named was the authors' reply to the reviewers and not the paper, and
that file carries the title of the paper inside it, so a title check does not catch it. Nothing
guards it today beyond the four free checks of issue 8 and the judge of issue 12. That is why it is
the last route, and why the first measurement for a search service other than arXiv has to count
how often it reads the wrong document.

PubMed Central has the same trap in a form the code does catch. A record there carries the
reviewers' reports and the authors' replies as sub-articles, each with an abstract and a body of
its own, so reading the whole document would quote a reviewer as the author. This route reads the
paper's own body and nothing deeper.

A parsed PDF shorter than 500 characters is not a read. A scanned paper is a picture of a paper, so
it parses to a page number and nothing else, and a gap sentence lives in a discussion that is
thousands of characters long.

The measurement the ticket asks for, run on 8 December against the 26 agriculture papers one seed
query returned. Route one alone read 15 of them. All four routes read 25 of them. The winning route
was arXiv HTML 15, arXiv's own PDF 10, and one paper no route could read.

Two routes read nothing in that run. PubMed Central read none, because an arXiv paper about crops
is not in a medical repository. The repository copy read none either, because arXiv's own PDF
answered first for every one of these papers. Both routes stay: the launch catalog covers
healthcare as well, and the day a search service other than arXiv is added, those two are the only
routes a paper from it has. `fynd fetch-rate` is the one query that reports these numbers from the
database.

The order of the two PDF routes was the other way round until the review of 8 December. With the
repository copy first, 6 of these papers were read from a repository rather than from arXiv, and
one of those 6 was the authors' reply to the reviewers. The copy that is certainly the paper now
goes first.

Cost to change later: low. A route is one class and one line in `fynd.fulltext.every_route`, and
the rate is one query.

---

## 2026-12-07: full_text_source holds the route, and run_steps points at a paper without a key

Two column decisions, both made while issue 6 was written.

`papers.full_text_source` used to hold the address of the page a run read. It now holds the route
that produced the words, for example `arxiv html`. The ticket asks for the share each route reads,
and that is one query over this column. The address of the copy rides in the `run_steps` row for
that fetch instead, which is where a reader looks when they want the page itself.

`run_steps.paper_id` carries an id and no foreign key. It is the only such column in the schema,
and the reason is the two connections of the 3 December entry. The record of a run rides on the
`bookkeeping` connection so that it survives the rollback of the work. Papers live in the work
transaction. The bookkeeping connection cannot see a paper the work has not committed, so a
foreign key refuses every row, which is what the first version of this column did in the tests. A
key would also tie the record of a run to rows a failed run is meant to throw away.

Cost to change later: low for the first one, because the route is written in one place and read in
one query. The second one is a property of the two connections, so it stands as long as they do.

---

## 2026-12-06: A run stops at 4 proposals or 20 readable papers

A run needs a stop, and the stop is not about money. The owner's key is prepaid and a visitor pays
with their own key, so the thing a limit protects is the visitor's patience and the request timeout
of the free service that executes the run.

So a run has two stops, and the first one to fire wins. The goal stop is 4 proposals, which is the
launch sample size of the 3 December entry, so a healthy run ends when it has produced what it came
for. The safety net is 20 papers the run could read, which catches a phrase that reads papers and
yields nothing.

The net counts papers it could read, not papers it found, because the measurement of 3 December says
one paper in five has no readable full text.

Twenty is the same number the off switch already uses as enough evidence to judge a phrase, so the
system holds one number instead of two. At the measured 17 seconds to pull gap sentences from one
paper, 20 readable papers is under 6 minutes of model time. That fits the request timeout of the
free service of the 4 December entry, and the run stays watchable, because the first proposal
appears long before the last paper is read.

Two things were added on the same day, when the code was written, and both belong to this entry.

The run walks one paper at a time, through every step, rather than one step at a time over every
paper. Draining the papers first would mean the goal stop could never fire first, because the run
would already have read twenty papers before it wrote its first proposal. A visitor watching the run
also needs the first proposal early, which the same shape gives.

There is a third stop, which is a guard and not a rule: a run gives up after forty attempts to read
a paper. The rule counts papers the run could read, so a day on which every fetch fails would
otherwise read nothing and try forever. Forty is twice the paper limit, which leaves room for the
measured failure rate of one paper in five.

A run that hit any stop records `capped` in its step counts, because the search window may only move
past a run that read everything it found. Without it, the papers a stopped run skipped would be out
of reach for good.

Cost to change later: none. Both numbers are stops in one loop, and the conversion rate from papers
to proposals is still unmeasured, so both move once issues 6 and 8 run.

---

## 2026-12-06: Prepaid credit is the cap, so issue 4 ships as logging only

The ten pound monthly cap of NFR15 leaves version 1 as code. The owner's model key is prepaid, so
the provider refuses the next call once the credit runs out. That ceiling is harder than any check
Fynd can write. A run that meets the refusal already keeps its row and its reason, because migration
002 added `failure_reason` and `discover` writes it on the way out.

So a cap inside Fynd buys a tidier stop message and nothing else. What issue 4 was worth was the
measurement, and that landed on 3 December. One proposal costs $0.0766 and 53 seconds, so ten pounds
is about 164 proposals.

The payer column goes with the cap. A monthly sum across runs counts a visitor's spend against the
owner's ceiling, so `discovery_runs` needed a column saying whose key paid. Nothing else asks that
question. FR27 reports the cost of one run to the visitor who paid for it, and that sum filters by
`discovery_run_id` alone.

What stays is the logging issue 3 built. Every paid call writes a `model_calls` row with the model,
the token counts, the cost and the duration. The row goes through the `bookkeeping` connection, so
it survives the rollback of the work.

Cost to change later: low. The rows a cap reads are already written on every run. A cap becomes one
query over `model_calls`, plus a payer column on `discovery_runs`, on the day the owner moves from a
prepaid key to a billed one.

---

## 2026-12-05: One box and a feed, not a dropdown of domains

*(Reopened 6 December 2026. The part that stands is the cheap half: the home page shows real
proposals before it asks the visitor for anything. Whether the input is a text box, the two
filters, or something else is now an open question against the front end ticket, because the data
is identical either way: every proposal carries both domains as columns whatever the page offers.
The ranking mechanism below is deferred with it.)*

The home page asks for nothing before it shows something. A visitor lands on a feed of real
proposals, and one text box above the feed takes any words at all, for example "I like security but
I hate maths". The words re-rank the feed. The problem domain and the research domain stay in the
data and stay on the cards as tags, and they stop being the way in.

The question behind this was whether a dropdown of five problem domains gives a visitor enough to
do. It does not, and more domains do not fix it. A dropdown demands that the visitor already knows
the answer, and the user this product is built for is the student who does not. A text box costs
them nothing to produce, because a half formed sentence is still a useful signal.

The products the owner named as the standard were checked for a shared shape: Claude, ChatGPT,
Grammarly, YouTube, Instagram, Handy and sleepcalculator.com. See
[references.md](../references.md). None of them opens with a list of categories. Each one is
excellent at a single job, and each one either takes free text, takes one key press, or shows
something good before the visitor does anything.

What a student discards on is not the domain. It is themselves, and the three sentences they would
use are "I cannot build that in six months", "I do not want to touch that technology" and "that
looks like the generic application again". A text box can carry all three. A dropdown carries none.

Cost to change later: low, and lower now than after the catalog pages exist. The ranking is one
query over a few hundred rows, and the feed is the domain page with the filter removed.

---

## 2026-12-05: The model key is asked for after the visitor presses start

The first screen holds no key box. The replay is what a new visitor meets, and the key is asked for
only after they press start on a real run.

Asking a stranger for a paid key before they have read one proposal is the single step on the home
page that loses them. Nothing else changes, because NFR21 already holds the key in memory for the
length of the run only.

Cost to change later: none. It is the order of two fields on one page.

---

## 2026-12-05: A visitor judges a sentence while the run executes

A run takes about three minutes, and the run screen now gives the visitor something to do that is
part of the product rather than beside it. The screen shows one real sentence from a paper the run
just fetched and asks whether it states a gap that a student could build on. Three buttons answer:
a real gap, too broad, not a gap. The screen then shows what the model judged, and links the paper
so the visitor can find the sentence in place.

This replaces the idea of a game in the waiting time. The owner saw that idea in ScholarScout,
which he describes as running a small arcade game while the agent works, in the style of the Chrome
offline game. See [references.md](../references.md). A game fills the wait and nothing else. Judging a sentence fills the wait, teaches the one skill the student arrived
without, and leaves a labeled sentence behind. The labels are the training set that does not exist
yet, and they are a second opinion to measure the judge against.

Nothing is published from a visitor tap. The labels are stored and compared, and the judge score
stays the gate.

Cost to change later: low. It is one table of labels and one panel on the run screen.

---

## 2026-12-05: The topic forecast and the tuned gap model leave version 1

FR25 forecast whether a topic is emerging or saturated from its publication trend. FR26 used a
tuned small model to find gap sentences. Both leave version 1.

The forecast cannot be shown to be right. A count of papers a year is not evidence that a topic has
room left in it, and there is no graded set that would settle it, so the label would sit on a
student's screen with nothing behind it. Fynd publishes only claims it can check, and that rule
already removed the dataset claims on 28 November.

The tuned model has no labels. Fine tuning needs graded gap sentences, and the project holds none
today. The visitor labels of the decision above are how that set gets built, so the tuned model
becomes work that follows a measurement instead of work that precedes one.

What stays is the part that an employer can read a number from: the search loop, the retrieval
measurements of recall and nDCG against a graded set, the judge agreement against twenty graded
proposals, the four free checks, the cost per published proposal and the per step trace.

Cost to change later: none, because neither was built. Both return by writing the issue again.

---

## 2026-12-06: The board was checked against the documents, and five things were wrong

Every section was read against docs/PRD.md, this file, docs/CONTEXT.md and the open issues. Five
errors were found and fixed, and one of them was a real conflict rather than a stale label.

Section 5 said a proposal publishes because "you approved it, in version 1", and that the published
date comes from the approve click. The review queue left version 1 on 3 December. The score is the
gate, and the date comes from the publish that the score triggered.

Section 6 listed the shortlist and the report button on the proposal page. Both sit in the Later
list of docs/PRD.md, so they are marked as later and only the PDF export stands.

Section 3 had no `run_steps`, which issue 27 adds and which the replay reads. It is on the board
now, beside `chunks` and `sentence_labels`.

Sections 8 and 9 carried no number, and the catalog server of issue 30 appeared nowhere. Both have
numbers now, the run service names its two MCP servers, and section 9 holds a fourth flow for a
student calling the catalog from inside an assistant.

The real conflict. The cost rule says nothing paid runs until a quote has passed the four free
checks, and section 2 repeated it. That is not true of the pipeline as drawn: step 3 calls a model
to find gap sentences, and steps 1 and 2 now call an embedding model, all before the checks at step
4. The rule holds for the two expensive calls, which are the writer at step 7 and the judge at step
8, and it never held for the cheap ones. The board now says that, and so does this entry. The money
the cheap calls spend is small and it is still counted in `model_calls`, so the cap still sees it.

One thing deliberately not changed: the nine steps keep their numbers. Ranking by meaning folds
into step 1 and chunking folds into step 2, because the step numbers are written into code
comments, the ticket board and this file, and renaming them would cost more than it buys.

Cost to change later: none. These were labels, except the cost rule, which is now stated correctly
in one place instead of two.

---

## 2026-12-06: The overview is redrawn, and the board is readable by a beginner

Section 1 was two weeks behind. It showed a laptop pipeline and a static site, and nothing else,
so a reader could not see the run service, the visitor who brings a key, the chunks and their
vectors, the trace, or the free copy route. It is redrawn.

What is new in it: three people instead of two, the run service beside the laptop with the note
that the same code runs in both, a Neon container with four groups of tables, Langfuse as a dashed
box, the nine steps re-written to match today, and an outside band that names the full text routes
in order.

The readability rule is the part worth keeping. A yellow number marks each stage of one run, 1 to
8, and a line of plain words under the diagram says what each number means. A beginner can follow
the numbers and get the whole story. Every technical name stays on the board beside its plain line,
so nothing is dumbed down, and the legend now says in one line what a box is: a thing you deploy,
pay for, and debug.

The idea of numbering the path came from the interview boards at
https://github.com/swaymun/system-design-excalidraws, which build a design in stages and keep the
requirements and the arithmetic on the board beside the drawing. What is not taken from them is the
wall of paragraphs: the reasoning lives in this file, and the board holds boxes and labels, which
is the rule from 1 December.

Cost to change later: none. It is boxes and labels.

---

## 2026-12-06: Visitor answers live in sentence_labels

The judge panel of FR35 writes one `sentence_labels` row per answer: `id`, `quote_id`,
`answer`, `model_answer`, `discovery_run_id` and `labeled_at`. No identity for the person is
stored, which keeps NFR16 true.

Storing the model's answer beside the visitor's is the whole point. The pair is what measures
agreement, and the same pair is the labeled example a tuned model would train on later. A row that
held only the visitor's answer would have to be joined back to a model call that may never be
repeated.

The panel shows sentences from the run that is executing first, because those are on screen for a
reason, and falls back to the least labeled sentences in the database when the run has none ready.
That keeps a quiet day useful and keeps the replay honest.

Nothing a visitor taps publishes or rejects a proposal. The judge score stays the gate.

Cost to change later: low. It is one table and one panel.

---

## 2026-12-06: The launch queries aim at three research domains

The queries that seed the launch catalog aim at the research domains employers hire for, and the
problem domain falls out of whatever papers come back.

Two problems share one answer. The first is the fetch rate of the 5 December entry: work on
retrieval, agents, evaluation and model deployment is published on arXiv first, with full text in
the open, where much of clinical and mechanical engineering sits behind a publisher. The second is
what a student gets out of Fynd: a proposal in these areas demonstrates skills that are in demand,
where another full-stack application does not.

The demand is checked and not assumed. AI engineer is the fastest growing job title in the United
States on LinkedIn's own list, and the skills named repeatedly across the 2026 hiring write-ups are
retrieval-augmented generation, agents, evaluation, fine tuning, and model deployment with Docker,
Kubernetes and monitoring. The links are in [references.md](../references.md).

The vocabulary matters here, because the first draft of this idea got it backwards. Machine
learning, artificial intelligence engineering and model deployment are **research domains** in
[CONTEXT.md](../CONTEXT.md), not problem domains. The catalog is still browsed by problem domain,
every proposal still carries one of each, and `domain_queries` still keys on the problem domain.
What changes is only the words inside a query: each one pairs a problem domain with a research
angle.

Forward deployed engineering is not on the list. It is a job title and not a discipline, and it has
no literature behind it, so no query can find a paper that states a gap in it. The paper-backed
neighbors are agent evaluation, retrieval systems and model serving, and a student who builds one of
those can still use the job title on a CV.

The three launch problem domains are healthcare, agriculture and energy. Each already has material
in this repository: the graded retrieval set is United Kingdom household energy forecasting, and the
five papers in `prototype/` are crop disease work.

The nine seed queries, written by hand, with `domain_queries.source` set to `hand, research domain
seed`:

| Problem domain | Research angle | Query |
|---|---|---|
| healthcare | applied machine learning | clinical decision support machine learning limitations |
| healthcare | retrieval and agents | retrieval augmented generation clinical notes evaluation |
| healthcare | deployment and monitoring | machine learning model drift hospital deployment |
| agriculture | applied machine learning | crop disease detection model generalisation across regions |
| agriculture | retrieval and agents | agricultural advisory language model grounding |
| agriculture | deployment and monitoring | plant disease model on embedded devices limitations |
| energy | applied machine learning | household energy forecasting limitations |
| energy | retrieval and agents | energy data question answering over documents |
| energy | deployment and monitoring | load forecasting model retraining in production |

These are starting words and not a commitment. The off switch of the 1 December entry still runs:
a query with at least 3 runs and at least 20 papers and no quote kept turns itself off, so a bad
line in this table removes itself.

The measurement moves with them. The fetch rate before and after the OpenAlex route, in issue 6, is
re-run against one of these topics as well as the energy set, because a rate measured only on
energy says nothing about where the launch catalog will come from.

Cost to change later: none. These are rows, and the off switch already expects some of them to be
wrong.

---

## 2026-12-05: Ask where a free copy lives, before dropping a paper

The measured runs say 5 of 20 papers reach a full text Fynd can read. That number limits every step
that comes after it, including the retrieval chain of the entry below, so it is fixed first.

The cause is the route list and not the parser. Today a paper is read from arXiv HTML or from
PubMed Central XML, and a paper in neither place is dropped. Those are two repositories, and most
open-access papers live somewhere else, often as the accepted manuscript in a university
repository while the publisher's own page stays behind a paywall.

So a third route goes in. OpenAlex returns `best_oa_location` for a paper, which names a free copy
when one exists, and the PDF parser reads it. OpenAlex is chosen over Unpaywall, which holds the
same kind of answer, because OpenAlex already sits in the paper search and needs no key and no
email parameter. PaperQA2 calls Unpaywall for exactly this job, which is recorded in
[references.md](../references.md).

The search asks only for papers with an open copy, and the run still records how many the query
returned in total. One number without the other cannot say whether the query is wrong or the pool
is closed.

Europe PubMed Central and CORE are not added yet. The rule is to measure the three routes first.
If the rate reaches roughly 12 of 20, the papers still missing are closed in earnest, and a fourth
adapter buys little for its own failure modes.

The fetch rate becomes a published number, per route, on the pipeline health screen. It is one
query over `papers.full_text_source` and `papers.outcome`, it says where the next day of work
belongs, and it is measured before and after this change against the same graded set.

Cost to change later: low. A route is one branch in the adapter, and the rate is one query.

---

## 2026-12-05: LangChain owns split, embed and retrieve, and nothing else

LangChain enters the project for one job, which is the retrieval chain around the writer. It splits
a paper into chunks, embeds them, and fetches the chunks nearest a gap sentence. It sits behind the
`FullText` and `Models` seams, so `stubs.py` and the tests do not change.

Three parts of it earn their place. The splitter handles the work nobody enjoys writing twice,
which is splitting on paragraph, then sentence, then word, keeping an overlap so a cut sentence
still appears whole in one chunk, and carrying the section heading onto every chunk. The embeddings
interface keeps one call shape, which is what makes a comparison of two embedding models a one line
change instead of two token counting paths. The retriever interface is what the evaluation helpers
expect.

Storage does not enter. The LangChain Postgres store creates its own tables beside the schema this
project designed, and a quote here already has identity, a paper, a section and a run. The vector
goes in a Fynd column through psycopg, as the 4 December entry on pgvector says.

LangGraph stays out. It would turn the nine steps into nodes and save state between them, and the
state is already saved: `run_steps` is the trace, `papers.outcome` and `papers.retry_after` are the
resume, and the savepoints keep a failed run's record. A checkpointer would be a second copy of
those facts in a store that SQL cannot read.

The writer now reads retrieved text and not one sentence. `write_proposal` receives the gap and the
chunks nearest it, for example the limitations paragraph beside the sentence, so the proposal can
say what the authors already tried. Four chunks of about 400 words add roughly 2,000 tokens, which
is a few cents on the measured $0.0766 a proposal. The quote rule does not move: the quote still
has to appear word for word in the paper.

The number that decides whether this stays: the same twenty gaps run through the writer with and
without the chunks, and the two mean judge scores published side by side. A flat result means the
chunks go, and the flat result is itself worth publishing.

One honest limit sits over all of it. The measured runs say 5 of 20 papers reach a full text Fynd
can read, so this chain touches about a quarter of what a run finds. If the experiment above comes
back flat, the fetch rate is the suspect before the chain is.

Cost to change later: low. The splitter is one module behind a seam, the chunk table is a
migration, and dropping LangChain is rewriting that one module.

---

## 2026-12-05: Chunks, the licence, and whose key pays for an embedding

Three rules go with the chain above.

A chunk is one section where the source has headings, which arXiv HTML and PubMed Central XML both
do, and a fixed window of about 1,000 characters with 150 of overlap where it does not. A section
chunk is also what makes `quotes.paper_section` mean something.

The chunk row stores the embedding and the section name always, and the chunk text only when the
licence allows it, which is the rule R4 in docs/PRD.md already sets for full text. A paragraph is
not a short quote. A column records which case the row is, and a chunk with no stored text is
re-fetched the way NFR3 already re-fetches for verification.

The embedding model is a second provider choice, separate from the writer and the judge. A visitor
who pastes a key for a provider that serves no embedding model of its own gets keyword ranking for
that run, and the run screen says so in one line. Nobody is charged for a service their key cannot
reach, and both paths publish their own measurement.

Every row records the embedding model name and the vector dimension, and every published recall and
nDCG names the model beside the number. Without that, re-embedding silently invalidates every
number the project ever published.

Cost to change later: low. All four are columns and one branch.

---

## 2026-12-05: The catalog becomes an MCP server

The catalog moves out of the Later list and becomes a read-only Model Context Protocol server, so a
student inside Claude or ChatGPT adds one URL and reads Fynd proposals there. Three tools:
`search_proposals` with the two domain filters, `get_proposal`, and `list_domains`.

It is the cheapest thing this project can ship. The queries are the ones the catalog pages already
need, nothing writes, and no model is called, so a call costs nothing and can break nothing. What
it buys is the sentence that separates Fynd from a web search agent: the proposal it returns holds
a quote that was checked against the real paper.

Public, with no key, and a rate limit per address and a cap of 20 results a call. A key would stop
nobody from reading the same proposals on the website, so it would buy only a feeling of control.
The limit exists for the database and not for the content.

It runs beside the run service on whatever issue 14 picks, which keeps one deploy, one Terraform
file and one budget alert. It is split out only if a measurement shows a hammered catalog slowing a
watched run, and `run_steps` shows that before a visitor feels it.

It is built after the catalog pages of issue 13, because the tools return what those pages show.
This is separate from FR33, which exposes the paper finding tools of the loop. Those call models and
spend money, so they stay their own question.

Cost to change later: low. It is a read-only service over existing queries.

---

## 2026-12-05: Four claims in these entries are unverified

Written down so nobody builds on them without looking. One: no embedding model of its own at
Anthropic. Two: the price of a small OpenAI embedding model, used here as about $0.02 for a million
tokens. Three: the LangChain Postgres store creating its own tables. Four: the size LangChain adds
to a deployment, guessed at 50 to 100 MB.

Prices and model lineups move. Read the provider's own pricing page before the ticket is written,
and install the library once to measure the last two.

Cost to change later: none. They are facts, and a wrong one changes a ticket and not a design.

---

## 2026-12-05: An architecture section and a flow section, drawn like the reference board

Section 8 draws one box per running piece, with the technology written under the name. Section 9
draws three flows as numbered strips. Section 1 already shows the shape, but it names Neon and
Cloudflare Pages only, so a reader cannot see what the project is built with without reading the
whole decisions file.

Both sections copy the drawing style of the MarshalDesk board in
[references.md](../references.md): a name in bold with one line of role under it, a color per
piece, a dashed border for a piece that is not built yet, a bordered container for the database and
its tables, and a short label on every arrow.

Section 8 groups the pieces as the browser, the run service, the pipeline, the database, and the
outside services. The run endpoint keeps both candidates on the board, AWS Lambda and Cloud Run,
because issue 14 has not had its design round yet, and a board that names a choice nobody made is a
lie on the wall.

Section 9 holds the three flows: a visitor with no key watching a recorded run, a visitor running
with their own key, and a proposal reaching every student. Each strip ends with the line that
matters most about it, which is where a run stops, what a failed push costs, and what the replay
proves.

The red border carries the same meaning it carries in section 1, so the paid steps and the models
are the only red boxes. The free tier of every hosted piece is written beside its name, because
NFR22 promises the deploy costs nothing.

Cost to change later: none. These are boxes and labels.

---

## 2026-12-05: Diagram draft 6, and a seventh section for the loop

The board had drifted behind the written decisions, so four sections changed.

Section 1 names the run server beside the laptop, shows the visitor who brings a key, renames the
review screen to the grading screen, and drops the tuned model from the outside services.

Section 4 starts the publish path at the judge score instead of at an approve click, which is what
the 3 December decision already said in words.

Section 6 replaces the admin review screen with the run screen, leads the home page with the run,
and adds the grading screen as its own box.

Section 7 is new. It draws the search loop as a loop, with the arrow from the checks back to the
query writer, and it holds the three stored sets that measure the work: the graded paper set, the
twenty graded proposals, and the visitor labels. The cut items sit under it in a dashed box, so the
board records what was removed and why.

Cost to change later: none. These are boxes and labels.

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
`title_mismatch`. A check constraint allows no others. (Migration 006 of 11 December adds
`quoted`, for the reason in the entry at the top of this file.) `used` gave at least one kept quote and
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
