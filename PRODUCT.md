# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: a final-year computer science bachelor student who has no project idea and about three to
four weeks to get one approved. The student browses, because a student with no idea cannot type a
description of what they want. Westminster students first, other computer science bachelor students
later.

Secondary: a student with a vague interest, for example "something in cyber security". The two
domain filters serve them. No feature is built only for them.

Stakeholders, not users: supervisors and lecturers. They do not use the pages, but their
expectations set the bar for a good proposal.

Out of scope: a student who already has an idea or a gap.

The owner graduated, and the project also shows artificial intelligence engineering work to
employers. The front end still serves the student first (confirmed 24 Dec 2026). The employer story
lives in the repository, the documents and the engineering, not in the layout of the pages.

## Product Purpose

Fynd is a browsable, auto-updating catalog of research-backed final-year project proposals. It finds
a real unsolved problem inside an open-access research paper and hands the student the blueprint to
build the solution. Success means a student with no idea can shortlist a few defensible proposals in
under twenty minutes, and every published claim holds up to a one-minute check by the reader.

## Positioning

Every proposal stays attached to a sentence a researcher published. The quoted sentence must appear
in the paper character for character, the title must match the record, the link must open, and the
paper must be from the last five years. A failed check drops the quote or the paper and stores the
reason, so a run reads back later. A chatbot writes an idea that sounds right. Fynd publishes only
claims it can check, and it publishes what it threw away.

## Operating Context

Desktop first, mobile later (PRD section 2). The student arrives in the first weeks of the academic
year, under time pressure, and the usage spike falls in the first two weeks of September. The
student compares several proposals, shortlists a few, and takes one artifact into a supervisor
meeting. Alongside Fynd the student uses Google Scholar, Semantic Scholar, ScienceDirect, PubMed and
chatbots, and all of those failed them in a way the PRD records.

## Capabilities and Constraints

Confirmed functionality for version 1:

- A feed of published proposals, with a filter for problem domain and a filter for research domain.
  Both lists are fixed, and one proposal holds one value of each.
- A proposal detail page carrying the plain-English problem, the papers with working links, the exact
  quoted sentences with a plain-English summary of each, the existing solutions and where they fall
  short, how the proposed software addresses the gap, the two domain tags, and a getting-started
  guide of starting points.
- A PDF export, one file per proposal.
- The visitor label question: one real sentence from a running run, three answers, then the model
  verdict and the paper link. No visitor answer publishes or rejects a proposal.

Technical facts the pages must respect:

- The catalog pages are a Next.js static export, hosted on Vercel.
- The build reads one file, `web/data/site.json`, written by `fynd export`. That file is in the
  repository, so a push is all Vercel needs to rebuild the site.
- Pages are static or cached, so a student can still browse when the pipeline or the backend fails.
- When part of the system is unavailable, the site shows a banner naming what is affected.
- Every proposal shows a "last verified" date.
- Domain and proposal pages load in under 2.5 seconds on a normal connection.

Terminology lives in `docs/CONTEXT.md`. A problem domain is the field the problem sits in, for
example healthcare. A research domain is the technology area, for example machine learning.

Undecided, recorded and not invented:

- FR34, the shape of the input above the feed, stays open since 6 Dec 2026. The owner leans toward
  leading with the promise sentence of the README rather than a text box (24 Dec 2026). What stands
  is that the feed shows real proposals before the visitor acts, and that no list of problem domains
  stands between the visitor and the proposals.
- Whether a free-text box, a start-a-run control, or the recorded replay sits under that sentence.
- Monetisation after version 1.

Deferred to later, not absent by accident: shortlist saved in the browser, the request-ideas panel
with live progress, scheduled runs, the report-a-problem button, scheduled link re-checking, and the
mobile layout.

## Brand Commitments

The name is Fynd. The product promise, as the README states it: "We find a real, unsolved problem
inside a research paper, and hand you the blueprint to build the solution."

Voice, confirmed by the existing documents and code comments: plain day-to-day words, short
sentences, the example and the real number before the abstraction, and no glossary term left
unglossed in front of a reader. A claim carries its measurement, for example $0.0766 per proposal,
measured and not estimated.

## Evidence on Hand

Real published proposals: none yet (confirmed 24 Dec 2026). `web/data/site.json` is currently a copy
of `web/data/site.example.json`, and every title, sentence, paper and link in it is made up and says
so in its own text. Design against the example shape, and do not present example content as real.

Measured numbers that are real: $0.0766 in model calls per proposal, and a £10 monthly ceiling held
by prepaid credit.

Real assets in the repository: the run diagram at `docs/diagrams/`, the system diagrams at
`system-design.excalidraw`, and the ticket options board at `docs/system-design/tickets.excalidraw`.

Nothing exists for: testimonials, user research beyond the owner and a few friends, press, student
usage numbers, or screenshots of a finished product.

## Product Principles

1. Publish only what a reader can check in about a minute. A quote, a link and a date beat an
   assertion.
2. Show the rejections. The reason a paper or a quote was thrown away is part of the product, not
   waste.
3. The student browses and compares. Nothing asks them to describe an idea they do not have.
4. Plain English next to the exact quote. The student who cannot read a paper still gets the
   evidence.
5. Free to browse, always, and no account.

## Accessibility & Inclusion

WCAG 2.2 AA is the required standard: full keyboard navigation, screen reader labels, sufficient
color contrast, and visible focus states. Animations respect the reduce-motion setting. The audience
reads English as a second language in many cases, which is why the plain-English summary sits next
to every quote. No personal data is stored, and there is no sign-in.
