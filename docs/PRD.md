# Fynd: Product Requirements Document

**Status:** v1.0, complete (21 Nov 2026). Amended 28 Nov 2026, 3 Dec 2026, 4 Dec 2026, 5 Dec 2026 and 6 Dec 2026 during system design: see docs/system-design/decisions.md for the reasoning behind every change. The 3 December amendment changes who pays for a discovery run and removes the review queue from version 1. The 4 December amendment makes the watched run the thing the home page leads with. It also brings four items into version 1 from the Later list: the agent loop, the retrieval ranking, the tool server and the cloud deploy. The 6 December amendment names the three launch problem domains and aims their seed queries at three research domains. The 5 December amendment makes the home page one text box over a feed, asks for the model key only after the visitor presses start, gives the visitor a sentence to judge while a run executes, and removes the topic forecast and the tuned gap model from version 1. New requirements are appended with the next free number rather than inserted, so every existing reference to a number still points at the same requirement.
**Owner:** Deshan
**Last updated:** 6 Dec 2026

**One-line summary:** A browsable, auto-updating catalog of research-backed final-year project proposals, so a computer science student with no idea can pick a well-researched, defensible project before their first supervisor meeting.

**How this doc is written:** every decision is made by the owner. Each section is drafted first by the owner, critiqued, then decided and locked. Each decision records a one-line "why" so it can be defended later.

---

## 1. Problem and evidence

### Problem

Most university final-year students don't have an idea about what to build, and they need one within the first few weeks to progress. If they don't get the idea right, they end up with a generic project such as a weather app, a to-do app or another generic full-stack application.

Many supervisors expect a solution to a real-world problem, backed by academic research. But reading and understanding research papers is not easy, and neither is spotting a gap or limitation and turning it into a software solution.

### Why existing options fail

| Option | Where it falls short |
|---|---|
| Supervisor project list | Rarely updated, the same projects again and again. Only titles (e.g. "recipe app with Flutter"), no full story, so students end up building a generic app. |
| ChatGPT and other LLMs | Can hallucinate, confidently give false information and fabricated ("ghost") links. Output can be inaccurate or irrelevant. |
| Google Scholar / Semantic Scholar | You need to know the exact keywords. Even when you find papers, the terminology and writing style are hard to understand. |
| Copying a friend's project | No ownership: the student can't explain why they built it, and supervisors may see duplicates. |

### Evidence

**Known (observed in own and friends' experience, small sample):**
- Students often have no idea within the first few weeks.
- Research papers are hard to understand (owner and friends).
- Students who pick a weak idea end up with generic CRUD apps (e.g. a close friend built a recipe app with nothing new, not even a custom algorithm).
- Supervisor project lists rarely change.
- LLMs gave a friend fabricated links and inaccurate or irrelevant output.

**Nuance:** some supervisors expect a research-backed problem, some accept a generic application.

**Assumed (not yet verified):**
- The product would help any computer science bachelor student, not only at Westminster.

**To verify:**
- Ask 3 to 5 more students (or a lecturer): "How did you find your final-year idea, and what went wrong?"
- Test ChatGPT and Claude with web search on: 5 paper-backed final-year ideas. Check every link and every gap claim. Note: modern LLMs with search give fabricated links less often, so the more durable failures to test are whether the gap is real, still open, and buildable by one student.

### Cost of not solving it

If a student can't find an idea, they either do something similar to their friends or take what the supervisor recommends. Under time pressure, they may end up with a project outside their interest, using technologies they're not comfortable with. They may blindly use AI just to complete it, then get stuck in interviews when asked to defend their design decisions.

### Student motivation

A well-thought, well-researched idea satisfies the supervisor and gives the student a project they're proud of and can defend when applying for jobs.

---

## 2. Users

| Type | Status | Notes |
|---|---|---|
| No idea at all | **Primary (v1)** | Needs to browse and discover. |
| Vague interest (e.g. "something in cyber security") | **Secondary** | Served by the two domain filters. No features built only for them. |
| Already has an idea or gap | **Out of scope** | No reason to use a catalog. |
| Supervisors / lecturers | **Stakeholders, not users** | Don't use the app, but their expectations define a good proposal. |

**Scope:** Westminster computer science final-year students for v1. Other CS bachelor students later. Students are CS, but project domains vary (healthcare, energy, education, sports, etc.).

**Amended 3 December 2026.** The owner has graduated, and this project now exists to show artificial
intelligence engineering work to employers. The primary user above does not change, because a
student with no idea still cannot type a description of what they want, which is why the catalog is
browsed and not asked. What changes is who pays: the free sample is small, and a student who wants
more brings their own model key.

### Constraints

- **Timeline:** the final-year project runs from September to around May. Students have roughly 3 to 4 weeks to get an idea approved before they can start building.
- **Buildability:** every proposal must be buildable by one student in roughly six months, alongside other modules.
- **Usage spike:** first two weeks of September. The catalog must be fresh before then.
- **Skill varies:** some students can comfortably build full-stack apps, some can't. Some can read papers, some can't. Design decision: every entry has a plain-English summary next to the exact quote; the problem domain and research domain tags let students judge fit.
- **Device:** desktop first, mobile later.

---

## 3. Goals and non-goals

### Goals

| # | Goal | How it's checked |
|---|---|---|
| G1 | Correct links | Every link opens the right paper with the matching title, and the quoted sentence appears in it. No ghost links. |
| G2 | Specific evidence | Every cited passage directly states the problem, gap or limitation. Not the broad field (e.g. a machine learning security project cites ML security papers, not general ML papers). No references added just for the sake of having references. |
| G3 | Accurate plain-English summaries | The summary says only what the quoted passage says, nothing more. |
| G4 | Defensible proposals | Every entry shows: the problem or gap from the research; existing solutions and where they fall short; how the proposed software addresses the gap (a feature, a workflow or an algorithm). |
| G5 | Fast to a shortlist | A student with no idea can find a few proposals worth taking to their supervisor in under 20 minutes, and leaves with a PDF of each. *(Amended 26 Dec 2026: the shortlist was dropped, so the measure is the PDF the student leaves with.)* |

### Non-goals

- Writing the full code for students
- Designing their user interfaces
- Writing their final-year report
- Full build plans: the blueprint gives starting points, not a complete plan. The student still makes the real decisions.
- Replacing the supervisor: a proposal is a starting point for the supervisor discussion; supervisors help adjust scope and difficulty.
- Preventing plagiarism or duplicate project choices
- Students who already have an idea
- Mobile-first design (desktop first)
- Monetisation in v1 (audience is mostly students with little money; revisit later). *(Amended 3 Dec 2026: the project still charges nobody. A student who wants more than the free sample pays their own model provider directly with their own key, and no money reaches the project.)*
- A person reviewing proposals after launch. *(Added 3 Dec 2026, corrected 4 Dec 2026: the judge score is the gate, so no person works the review queue in v1. The queue itself still exists in the data, because `proposals.status` is a generated column and a proposal with no `published_at` and no `reject_reason` is already queued. The owner grades twenty proposals once, before launch, to measure the judge.)*
- User accounts and sign-in: no authentication in v1. *(Amended 26 Dec 2026: the browser-saved shortlist that stood in for an account is dropped too. See the 26 December entry in system-design/decisions.md.)*
- Subjective difficulty labels (easy/medium/hard): there's no standard metric, so the two domain tags are shown instead

---

## 4. Core user journeys

### Primary: no-idea student (rough)

1. Lands on homepage.
2. Sees the problem domains (healthcare, finance, transport, education...).
3. Clicks a problem domain, sees proposals.
4. Narrows down using the two filters: problem domain and research domain.
5. Opens a proposal detail page.
6. Exports a PDF of each proposal worth keeping, to take to the supervisor meeting.
   *(Amended 26 Dec 2026: a shortlist step stood here. The PDF is what the student leaves with.)*

### Secondary: vague-interest student

Same as primary, but jumps straight to a problem domain by scrolling (e.g. "education").

### Operator (owner)

1. Opens the admin page (owner-only access).
2. Sees the review queue: each proposal with judge scores and uncertain checks.
3. Compares the quote against the paper.
4. Approves, edits or rejects, with a short reason.
5. Reasons are stored and feed the evaluation set.
6. Checks pipeline health: runs today, cost today, failed runs, funnel numbers.

Launch phase: the first 20 proposals are all reviewed. After that, only borderline ones.

### Proposal entry and PDF contents

- The problem, in plain English
- Links to the research papers
- Exact quoted sentences from the papers describing the gap, results or limitations, with a plain-English summary of each
- Existing solutions and where they fall short
- How the proposed software addresses the gap
- The problem domain and the research domain, one value each from a fixed list
- A getting-started guide (starting points, not a full plan)

---

## 5. Functional requirements

**Status:** draft for owner review. Items marked *(proposed)* were not explicitly decided yet; accept, change or remove them.

There are two kinds of discovery run:
- **Scheduled runs** happen behind the scenes and keep the catalog growing.
- **Requested runs** are triggered by a student for a thin topic, and they watch progress on the page.

### 5.1 Catalog browsing

- **FR1.** The system shall show the problem domains (e.g. healthcare, finance, transport) on the homepage.
- **FR2.** The system shall let a student open a problem domain and see the proposals in it.
- **FR3.** *(Later.)* The system shall let a student search proposals by keyword. Not in v1: a student with no idea does not know what to type, and the two filters do the narrowing.
- **FR4.** The system shall let a student filter proposals by problem domain (e.g. healthcare, finance, transport) and by research domain (e.g. machine learning, cyber security, software engineering). Both lists are fixed, and a proposal holds one value of each.

### 5.2 Proposal detail page

- **FR5.** The system shall show, for each proposal:
  - the problem in plain English
  - the research papers, each with a working link
  - exact quoted sentences from each paper describing the gap, results or limitations, each with a plain-English summary
  - existing solutions and where they fall short
  - how the proposed software addresses the gap (a feature, workflow or algorithm)
  - the problem domain and the research domain
  - a getting-started guide with starting points, not a full plan

### 5.3 Export

- ~~**FR6.** The system shall let a student add a proposal to, or remove it from, a shortlist, saved in their browser without an account.~~ *(Removed 26 Dec 2026: built and taken out the same day. A list a reader loses with the next browser clear does nothing a browser bookmark and the PDF of FR8 do not already do. It returns with accounts, as issue 61.)*
- ~~**FR7.** The system shall let a student view their shortlist.~~ *(Removed 26 Dec 2026, with FR6.)*
- **FR8.** The system shall let a student export a proposal as a PDF containing everything in FR5, one PDF per proposal. The browser's own print dialog writes the file, over a print stylesheet that drops the site around the proposal.

### 5.4 Discovery request

Amended 3 December 2026. A requested run is paid for by the student who asks for it, with their own
model key, because the project holds no key after launch. The catalog a student browses first is a
small sample the owner paid for once, which is five problem domains of about twenty proposals at
launch. *(amended 4 Dec 2026: was one domain and four proposals, until the measured $0.0766 per
proposal showed a hundred of them cost about £6.)*

- **FR9.** The system shall offer a "find more ideas for this topic" panel on every problem domain, and the panel shall ask for the student's own model key. *(amended 3 Dec 2026: the panel is always offered, and the student pays. Amended 5 Dec 2026: the key box appears only after the student presses start, so the first screen asks for nothing.)*
- **FR10.** The system shall name the provider choices it has measured, with the accuracy, cost and speed of each, and shall refuse a provider it has not measured. *(amended 3 Dec 2026: replaces the rate limit, the CAPTCHA and the daily cost cap, which existed because the project paid)*
- **FR11.** The system shall show live progress on the page while a requested run executes, naming the step and the count, for example papers found and checks running.
- **FR12.** The system shall show each new proposal on the page as soon as it passes the checks. *(amended 3 Dec 2026: was "when the run finishes")*
- **FR13.** The system shall tell the student if a run produced no proposals that passed validation.
- **FR27.** The system shall tell the student, before a run starts, roughly what it will cost them and how long it will take. *(added 3 Dec 2026)*
- **FR28.** The system shall add a requested proposal to the catalog for every student when its judge score reaches the cut line, and shall mark every such proposal as produced and checked automatically. *(added 3 Dec 2026, replacing the review queue in version 1)*
- **FR29.** The system shall lead the home page with the run and not the catalog. A visitor starts a run or watches the replay, and reads the proposals of earlier runs below it. *(added 4 Dec 2026, amended 5 Dec 2026: the visitor no longer picks a problem domain from a list, see FR34)*
- **FR30.** The system shall offer a replay to a visitor with no model key. The replay plays one recorded run back, step by step. It shows the steps that failed and the steps that passed. *(added 4 Dec 2026, issue 27)*
- **FR31.** The system shall find papers with a loop. The loop shall read what a query returned, and shall write a different query when the checks reject everything. *(added 4 Dec 2026, issues 5 and 6)*
- **FR32.** The system shall rank the papers a query returns by meaning as well as by keyword. It shall publish two measurements against the graded set of docs/retrieval-set-grading-rule.md. Recall is the share of the relevant papers the ranking found. nDCG scores the ranking for putting the better papers higher. *(added 4 Dec 2026, issues 5 and 9)*
- **FR33.** The system shall expose the three tools of the paper-finding loop as a Model Context Protocol server. *(added 4 Dec 2026, issues 5 and 6)*
- **FR34.** *(Open since 6 Dec 2026: the shape of the input is not decided, and the data does not depend on it. What stands is that the feed shows real proposals before the visitor acts.)* The system shall put one text box above the feed on the home page, and the box shall accept any words, for example "I like security but I hate maths". The words shall re-rank the feed. No list of problem domains shall stand between the visitor and the proposals. The two domains stay as tags on each card. *(added 5 Dec 2026)*
- ~~**FR35.**~~ *(Removed 27 Dec 2026.)* Showing a visitor one sentence from the running run and asking whether it states a gap, then storing every answer as a labeled sentence. Nobody but the owner grades anything on this project, and no visitor was ever going to be asked. The one thing the labels uniquely bought was training data for FR26, the tuned gap model, and FR26 is already cut. Two of the six fault codes a reader can already tick on an idea page, "It does not match the paper" and "The quoted sentence looks wrong", carry what a reader can honestly tell us about a sentence.

### 5.5 Pipeline (behind the scenes)

- **FR14.** The system shall run scheduled discovery per problem domain.
- **FR15.** The system shall find relevant open-access papers with full text available, using academic search APIs, published within the last 5 years (rolling, e.g. 2021 onwards in 2026).
- **FR16.** The system shall extract candidate gaps, each tied to an exact passage from a paper.
- **FR17.** The system shall generate a proposal from each candidate gap.
- **FR18.** The system shall validate every proposal before publishing:
  - the link opens the right paper, the title matches, and the quote appears in it (G1)
  - every cited research paper was published within the last 5 years (existing apps and GitHub projects are exempt)
  - the quoted passage directly states the gap, not just the broad field (G2)
  - the plain-English summary says no more than the quote (G3)
  - existing solutions (apps, GitHub projects, newer papers) and their shortcomings are found (G4)
  - the proposal is clearly different from those existing solutions: a missing feature, a different platform (e.g. mobile where only desktop exists), an outcome users want but don't get, or a better approach (e.g. a faster or more accurate algorithm). Existing solutions are allowed; no difference is not.
  - the project meets the minimum scope: a full-stack application plus at least one additional technology (e.g. machine learning classification)
  - the project is buildable by one student in about six months
- **FR19.** The system shall merge duplicate gaps found in different papers into one proposal.
- **FR20.** The system shall publish only proposals that pass validation, and record why each rejected one failed.
- **FR22.** The system shall hold the first 20 proposals in a review queue (launch phase), then switch to queueing only borderline ones (passed all hard checks, middling judge scores). High scores publish, low scores are rejected.
- **FR23.** The system shall give the operator an admin page to see queued proposals with their judge scores, approve, edit or reject them with a reason, and see pipeline health (runs, cost, failures, funnel numbers).
- **FR24.** The system shall store operator decisions so they can be used to evaluate how often the judge agrees with a human.
- ~~**FR25.**~~ *(removed from version 1 on 5 Dec 2026.)* Grouping papers into topics and forecasting whether each topic is emerging or saturated. A count of papers a year is not evidence that a topic has room left in it, and no graded set exists that would settle it, so the label would carry nothing a student could check.
- ~~**FR26.**~~ *(removed from version 1 on 5 Dec 2026.)* A tuned small model to find gap and limitation sentences. Fine tuning needs graded sentences, and the project holds none. FR35 is how that set gets built, so the tuned model follows a measurement instead of preceding one.
- **FR21.** The system shall record pipeline numbers (candidates found, passed, rejected by reason). *(proposed: supports showing the pipeline's quality and the "why trust this over ChatGPT" answer)*

## 6. Non-functional requirements

**Status:** draft. Owner's direction: follow standard practices of popular software; show a banner when something is broken or unavailable; use free services wherever possible, with a stronger paid model only where quality needs it (e.g. turning citations into plain English). Specific numbers below are proposed defaults for owner review.

### Trust and accuracy

- **NFR1.** G1 to G3 are hard rules: a proposal that fails any of them is never published.
- **NFR2.** Each proposal shows a "report a problem" button (broken link, wrong quote, misleading summary). Reports send the proposal back to the review queue.
- **NFR3.** Each proposal shows a "last verified" date. Links are re-checked on a schedule, since papers move and links break over time.

### Performance

- **NFR4.** Domain and proposal pages load in under 2.5 seconds on a normal connection (Google's "good" Core Web Vitals threshold). *(proposed)*
- **NFR5.** Search results appear in under 1 second. *(proposed)*
- **NFR6.** A requested discovery run shows its first progress update within 5 seconds. If it takes longer than about 5 minutes, the page tells the student it's still running. *(proposed)*

### Accessibility

- **NFR7.** Meet WCAG 2.2 AA: full keyboard navigation, screen reader labels, sufficient colour contrast, visible focus states. *(proposed)*
- **NFR8.** Animations respect the user's "reduce motion" setting. *(proposed)*

### Availability and reliability

- **NFR9.** The catalog is served as cached or static pages, so students can still browse even if the backend or pipeline fails. *(proposed)*
- **NFR10.** When part of the system is unavailable (e.g. discovery requests), the site shows a banner explaining what's affected.
- **NFR11.** A failed pipeline run never publishes a partial proposal; failed steps retry safely without creating duplicates. *(proposed)*
- **NFR12.** The catalog is refreshed and checked before September, ahead of the first-two-weeks usage spike. *(proposed)*

### Cost

- **NFR13.** Use free tiers wherever possible: hosting, database, CAPTCHA, academic search APIs, GitHub API.
- **NFR14.** Use a stronger paid model only where quality needs it: plain-English summaries and the LLM judge. Cheaper or free models handle the other steps. Cheap hard checks (link, title, quote present, paper age) run first, so the stronger model is only called on candidates that already passed them.
- **NFR15.** A hard monthly spending cap of £10 on AI calls the project pays for. *(amended 3 Dec 2026: this covers only runs the owner starts, because a student's requested run is paid for by their own key. Measured on 3 December, one proposal costs $0.0766, so ten pounds is roughly 164 proposals.)* *(amended 6 Dec 2026: the owner's key is prepaid, so the provider enforces the ceiling and Fynd writes no cap check of its own. The cost logging of NFR19 stands.)*

### Security and privacy

- **NFR16.** No personal data is stored about students.
- **NFR17.** The admin page is accessible only to the owner. API keys stay on the server, never in the browser. *(proposed)*
- **NFR18.** Analytics, if used, are cookieless, or a consent banner is shown (UK cookie rules). *(proposed)*
- **NFR21.** A student's own model key is held in memory for the length of their run only. It is never written to the database, never written to a log, and never stored on the host. *(added 3 Dec 2026)*
- **NFR22.** The infrastructure that runs a student's discovery run costs nothing when idle and nothing in normal use. It runs inside a permanent free allowance on one cloud platform. Terraform describes it, and a budget alert set at zero guards it. *(added 4 Dec 2026)*

### Observability

- **NFR19.** Every pipeline run and every AI call is logged with its cost, duration and outcome, so failures and spending can be traced. *(proposed)*
- **NFR23.** Every step of every run writes a `run_steps` row, and the same step event is also sent to Langfuse, a hosted tracing service. A failed send to Langfuse never stops a run. *(added 4 Dec 2026)*
- **NFR20.** Use Sentry for error monitoring and user bug reports (crashes and broken features). Content problems (wrong quote, broken paper link) go through the report button in NFR2, into the review queue.

**Parked question for this section:** why would a student trust Fynd's catalog more than ChatGPT?

**Owner's draft answer:** unlike ChatGPT, the collection provides a variety of proposals with research papers, explains the identified gaps in simpler language, and gives a head start on how to build the solution. Finding an idea is easy. With ChatGPT, you either come up with an idea yourself or spend hours brainstorming, with no guarantee of a viable idea and the correct papers.

*Review note:* this answers why Fynd is more useful, not yet why it is more trustworthy. Consider adding the verification (FR18) and published pipeline numbers (FR21).

## 7. Success metrics

**Owner's framing:** this is a portfolio project first. Success means everything works as designed; sharing with real students comes after. Metrics are therefore split into what can be measured without users (now) and what needs users (later). Targets marked are for owner review.

### Quality (measured from the review queue and automated checks)

| Metric | Target | How it's measured |
|---|---|---|
| Published links that open the right paper with the quote present | 100% | Automated re-check (NFR3) |
| Judge agrees with owner's review decision | 80% or more | First 20 reviewed proposals |
| Proposals approved without edits | 70% or more | First 20 reviewed proposals |
| Problem reports per published proposal | Tracked, no target in v1 | Report button (NFR2) |

### System

| Metric | Target | How it's measured |
|---|---|---|
| AI cost per published proposal | Under £0.10 (allows 100+ proposals within the £10 cap) | Cost logging (NFR19) |
| Requested discovery run duration | Under 5 minutes | Pipeline logs |
| Page performance | "Good" Core Web Vitals | Lighthouse |
| Accessibility | No critical issues in an automated audit, plus a manual keyboard and screen reader pass | axe / Lighthouse, manual test |

### Product (later, once shared with students)

| Metric | Target | How it's measured |
|---|---|---|
| Time to a first PDF (G5) | Under 20 minutes | Watch 3 to 5 students use it once *(Amended 26 Dec 2026: was time to a shortlist, which no longer exists.)* |
| Students who export at least one PDF | Tracked | Cookieless analytics |

## 8. Scope: MVP vs later

### MVP

**Launch content:** 3 problem domains, about 20 published proposals each (about 60 in total). The three are healthcare, agriculture and energy, and the nine seed queries that fill them aim at three research domains: applied machine learning, retrieval and agents, and deployment and monitoring. *(Added 6 Dec 2026.)* Two reasons, and both are measurable. Work in those research domains is published on arXiv with full text in the open, which lifts the fetch rate that limits every later step. A proposal in those areas also demonstrates skills employers hire for, where another full-stack application does not. The queries and the demand evidence are in docs/system-design/decisions.md.

| Area | In the MVP |
|---|---|
| Student-facing | One box over a feed (FR34); the two domain filters (FR4); proposal detail page (FR5); PDF export, one per proposal (FR8) |
| Pipeline | Owner-triggered discovery run (script or admin button) to generate candidates; validation with hard checks and LLM judge (FR15 to FR20); cost logging (NFR19), with the £10 ceiling enforced by prepaid credit (NFR15) |
| Operator | The grading screen: twenty proposals graded once, before launch (FR24) |
| AI engineering | The search loop that rewrites its own query (FR31); ranking by meaning, measured as recall and nDCG against a graded set (FR32); the judge, measured as agreement with the owner on eighteen graded proposals; the cost per published proposal; the per step trace (NFR23) |

### Later

- ~~Shortlist saved in the browser (FR6, FR7)~~ *(Removed 26 Dec 2026. The saved list returns with accounts, as issue 61.)*
- "Request ideas" button with live progress (FR9 to FR13)
- Scheduled discovery runs (FR14)
- Report a problem button (NFR2)
- Scheduled link re-checking (NFR3)
- Sentry (NFR20)
- Mobile layout
- Other universities beyond Westminster
- Topic clustering and the emerging or saturated forecast *(moved out of v1 on 5 Dec 2026, was FR25, because the label cannot be shown to be right)*
- The tuned small model for gap sentences *(moved out of v1 on 5 Dec 2026, was FR26, because the labels do not exist yet. FR35 builds the set.)*
- MCP server exposing the catalog to AI assistants *(amended 4 Dec 2026: the server exposing the paper-finding tools is in v1 as FR31. Exposing the catalog itself stays here.)*
- ~~Moving to AWS with Terraform~~ *(moved into v1 on 4 Dec 2026, as NFR22 and issue 14, because a watched run needs a server)*

## 9. Risks and open questions

### Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Extracting text from paper PDFs.** Unclear whether code or a model should do it. | Prefer structured full text where it exists (e.g. arXiv HTML, PubMed Central XML). Otherwise use a code-based scientific PDF parser (e.g. GROBID). Use a model only as a fallback for papers the parser fails on, to protect the £10 cap. Final choice in system design. |
| R2 | **Paper layouts vary.** Columns, headers, footnotes and hyphenation can break extracted text, so a real quote may fail the "quote appears in the paper" check. | Normalise text before matching (whitespace, line breaks, hyphenation) and allow near-exact matching. Track false rejections in the review queue. |
| R3 | **Paywalls.** Some papers only expose the abstract, and limitations are usually in the discussion or conclusion, not the abstract. | Decided: open-access papers with full text only. Tools like Unpaywall can find legal open-access copies of otherwise paywalled papers. *(Decided 5 Dec 2026: OpenAlex `best_oa_location` is the route, because OpenAlex is already in the search and needs no key. See issue 6.)* |
| R4 | **Storing downloaded papers.** Keeping full papers may break copyright or licence terms. | Decided: always store metadata, short quotes and links. Store full text only when the paper's licence allows it (e.g. CC BY); otherwise process it temporarily and re-fetch when re-verifying. |
| R5 | **Copyright of quotes.** Quoting from papers. | Keep quotes short (a sentence or two), always attributed and linked to the source. Never reproduce whole paragraphs or sections. (Not legal advice.) |
| R6 | **Domain demand.** Students will probably pick the technology-heavy problem domains most. | Accepted. Not a problem for the MVP. |
| R7 | **Judge approves a weak or fake gap.** *(proposed)* | Hard checks first, review queue for the first 20 and borderline ones, report button later. |
| R8 | **Training data for the fine-tuned model.** *(proposed)* | Owner's review decisions and labelled gap sentences from reviewed papers become training data; size and labelling approach decided in system design. |
| R9 | **Scope: too many features, nothing finished.** *(proposed)* | Build core first (pipeline, validation, review, browse, detail, PDF), then clustering, forecasting and fine-tuning one at a time, so a working version always exists. |
| R10 | **Paper API limits or changes.** *(proposed)* | Cache API responses, respect rate limits, and keep the paper-search layer swappable between providers (Semantic Scholar, OpenAlex, arXiv). |

### Open questions

1. **Monetisation later:** owner is torn between a paid plan (AI calls cost money) and keeping students free. Revisit if AI costs regularly hit the £10 cap or usage grows beyond it.

---

## Reference projects

| Project | What it does | What to learn from it | How Fynd differs |
|---|---|---|---|
| [gpt-researcher](https://github.com/assafelovic/gpt-researcher) | Autonomous research agent: a planner splits a task into questions, execution agents gather and summarise sources while tracking where each came from, then a report is written. FastAPI backend, NextJS frontend, LangGraph multi-agent version, MCP client support, evals folder. | Planner/executor agent structure, source tracking, context filtering (BM25), project layout, evals. | It researches the open web on demand and writes a report. Fynd uses only open-access papers, verifies every quote exists in the paper, judges the gap, and publishes a reviewed catalog. Verification is the part it doesn't do. |
| [autoresearch](https://github.com/karpathy/autoresearch) | An agent edits LLM training code, trains for a fixed 5 minutes, keeps the change if a fixed metric improves, discards it otherwise, and repeats. | The loop pattern: change one thing, measure against a fixed metric, keep or discard. Applies to improving Fynd's prompts and judge against the golden set, and to fine-tuning experiments. | Different domain (model training, not research discovery). A pattern reference, not a feature reference. |

Check each project's licence before reusing any code directly.

---

## Decision log

| Decision | Why |
|---|---|
| Catalog, not on-demand idea generation | On-demand generation is what a frontier model already does; the value is in pre-verified, filtered, comparable entries. |
| Auto-updating via agents and tool calling | Not a fixed list; new papers and proposals get added over time. |
| Primary user: no-idea student | Students with an idea have no reason to use a catalog. |
| Westminster CS first | Narrower scope is easier to build and verify for. |
| No separate category, the problem domain is the browse unit | A category and a problem domain were the same idea twice. The homepage lists problem domains, and a domain page holds that domain's proposals. |
| Desktop first | Owner's choice for v1. |
| Blueprint as starting points | A full plan would recreate the original problem: students defending decisions they didn't make. |
| Two domain tags, not difficulty labels | No standard metric for difficulty; students and supervisors judge fit. The two domains are facts the proposal states anyway. |
| Plain-English summary on every entry | Many students can't easily read research papers. |
| Entries include existing solutions and shortcomings | Directly answers the supervisor question "why should anyone use this instead of existing solutions?" |
| No user accounts in v1 | Not worth the friction or personal-data obligations for this product. Everything is free to browse. |
| ~~Shortlist saved in the browser (local storage)~~ *(Removed 26 Dec 2026)* | The trade-off decided it: tied to one browser and device, and lost when browser data is cleared. A bookmark and the PDF already cover that, so the feature was built, measured against what it added, and taken out. |
| PDF export with no sign-in | Follows from no accounts. |
| "Request ideas for this topic" button, protected by per-IP rate limiting, a CAPTCHA and a global daily cost cap | More responsive to the student than passive logging; the protections stop bots running up AI costs without needing accounts. |
| Requested runs show live progress on the page | Student sees results without an account or email. Scheduled runs stay behind the scenes. |
| No monetisation in v1 | Audience is mostly students with little money; a paywall on an early product risks driving them away. Revisit if costs outgrow the £10 cap. |
| £10 monthly AI spending cap | Keeps the project affordable to run. |
| Stronger model for summaries and judging | These two steps decide trust; a weak judge publishes bad proposals. |
| Dataset availability and similar claims dropped | Fynd publishes only claims it can check. A dataset that exists is not a dataset with the right variables, and no free check can tell the difference. |
| Sentry for errors and bug reports | Easy for users to report broken features; owner sees crashes automatically. |
| PDF export, one per proposal | The artefact a student takes into the supervisor meeting. Keeps v1 simple. |
| Request button at 10 or fewer proposals | A thin problem domain gets a way to grow on demand. |
| Validation checks for a clear difference, not that nothing exists | Most problems already have some solution; a final-year project adds value through a missing feature, platform, outcome or better approach. |
| Review everything at launch, then only borderline proposals (option C) | Catches judge mistakes early, and the operator's decisions become a labelled dataset to measure judge accuracy. Trade-off: during launch, requested-run results show as "under review" rather than appearing instantly. |
| Launch review limited to the first 20 proposals | Enough to calibrate the judge without too much manual work. |
| Cited research papers within the last 5 years; apps and repos exempt | Matches the university rule for final-year research; keeps gaps current. Existing solutions show what exists, so their age doesn't matter. |
| MVP: browse, detail page, validation, review queue, clustering, forecasting, maybe fine-tuning; 3 problem domains x 20 proposals | Core catalog plus the AI engineering depth; other features added during development. |
| Owner-triggered discovery in the MVP; scheduling later | Validation needs candidates to work on; scheduling can come once the pipeline is reliable. |
| Cost cap and logging kept in the MVP | The MVP already calls a stronger paid model; a bug could overspend without it. |
| Emerging / saturated label shown on topics and their proposals | Forecasting runs per topic, so the label lives at topic level and is visible to students. |
| PDF export in the MVP | Completes the primary journey: the student leaves with something to take to the supervisor. |
| Full MVP scope kept, including clustering, forecasting and fine-tuning | Owner is willing to invest the time for a project he's interested in. |
| Open-access papers with full text only | Limitations and gaps are usually in the discussion or conclusion; the abstract alone isn't enough evidence. |
| Store metadata, quotes and links always; full text only where the licence allows | Balances copyright safety with faster re-verification. |
| Archive the old repo, start a new one | Clean history that matches this PRD, while the old work stays visible as part of the project's story. |
| v1 browsing: problem domain, then research domain | Students arrive from one of two sides, the field they care about or the technology they want to learn. These are also the two contributions a marker scores separately. No keyword search in v1, because a student with no idea does not know what to type. |
| Minimum scope: full-stack app plus one additional technology | Matches what supervisors expect as the bare minimum after the degree modules. |
