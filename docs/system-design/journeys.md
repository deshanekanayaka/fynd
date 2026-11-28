# Step 2: the three journeys, walked

Status: first draft, written for the owner to correct. Nothing here is decided.

A journey walk follows the data from the first action to the last. Every place the data stops,
changes shape, or waits is a candidate box on the diagram. Step 3 of
[method.md](./method.md) groups these stops into frames.

Read each walk and do two things. Mark any stop that is wrong or missing. Answer the open
questions, which are the places where two honest designs exist.

---

## Journey A: the student with no idea

1. The student opens the homepage and sees the broad categories.
2. The student opens a category and sees the proposals in it, with an emerging or saturated label
   on each topic.
3. The student narrows the list by additional technology, for example machine vision.
4. The student opens one proposal and reads the problem, the quotes, the existing solutions, the
   difference, the signals, and the getting started guide.
5. The student clicks a paper link and leaves Fynd for the publisher.
6. The student exports the proposal as a PDF.

What this walk tells us: the student path touches very little. The content of pages 1, 2 and 4 changes
only after the owner runs the pipeline. That is a handful of pages that change a few times a week,
read by everyone.

Open question A1. A category holds about 20 proposals. The whole list can sit on the page already.
Does the technology filter then run in the browser, or does it ask the server for a new list?

Open question A2. Does the PDF get made in the student's browser from the page they are looking at,
or on the server from the database?

---

## Journey B: the owner runs discovery

1. The owner starts the script on the laptop and names a category.
2. The script asks an academic search service for papers from the last five years.
3. The script keeps only open access papers and fetches the full text.
4. The script finds candidate gap sentences in the text and records the exact quote for each.
5. The script merges gaps that several papers state in the same way.
6. The script searches for existing solutions, which are apps, repositories, and newer papers.
7. The script writes the proposal and the plain English summary of each quote.
8. The script runs the cheap hard checks: the link opens, the title matches, the quote appears, the
   paper is recent enough.
9. The script asks the judge model to score what survived.
10. The script routes each proposal by score to published, to the review queue, or to rejected with
    a reason.
11. The script writes the proposals, the run numbers, and the cost of every model call.

What this walk tells us: this is eleven stops against the student's six, and it is where all the
money and all the risk live. Steps 2, 3, 6, 7 and 9 each call something outside the laptop.

Open question B1. Step 7 calls a paid model and step 8 is cheap. Running them in this order pays to
write proposals that a free check then throws away. Do steps 4 and 8 pair up instead, so a quote
proves itself before anything paid runs on it?

Open question B2. Step 3 has four possible sources of full text, and the PRD lists them in order of
preference. Is that one box on the diagram or four?

---

## Journey C: the owner reviews the queue

1. The owner opens the admin page.
2. The owner sees the queued proposals with their judge scores and any uncertain check.
3. The owner opens one and compares the quote against the real paper.
4. The owner approves, edits, or rejects it, and writes a short reason.
5. The system stores that decision, so the judge can be measured against it later.
6. An approval publishes the proposal, which changes what the student sees.

What this walk tells us: step 6 is an arrow that points backwards, from the admin side to the
student side. It is the only place where the two halves of Fynd meet in the first version.

Open question C1. The owner needs the newest state every time they open this page. The student does
not. Does that make the admin page a different kind of page from the catalog?

---

## The candidate box list

These are the stops above, with the duplicates removed.

| Candidate box | Appears in | Starts work itself |
|---|---|---|
| Student browser | A | yes |
| Catalog pages, built ahead of time | A | no |
| Admin pages | C | no |
| Pipeline script on the laptop | B | yes |
| Academic search service | B | no |
| Full text sources | B | no |
| Existing solution search | B | no |
| Gap sentence model | B | no |
| Writer model and judge model | B | no |
| Database | A, B, C | no |
| Run log and cost ledger | B, C | no |

Eleven candidates is too many frames for one overview. Step 3 of the method groups them, and the
grouping question is which of these fail together and appear on the same bill.
