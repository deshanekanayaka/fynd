<h1 align="center">Fynd</h1>

<h3 align="center">Find a final-year software project you can explain to your supervisor.</h3>

<p align="center">
  Browse project ideas with the exact passage from a research paper, a plain-English
  explanation and a starting point for your build. Take the proposal away as a PDF.
</p>

<p align="center">
  <b><a href="https://fynd-sable.vercel.app">Open the catalog</a></b> &middot;
  <a href="#how-it-works">How it works</a> &middot;
  <a href="#questions">Questions</a> &middot;
  <a href="#getting-started">Getting started</a> &middot;
  <a href="docs/PRD.md">Requirements</a> &middot;
  <a href="docs/system-design/decisions.md">Design decisions</a>
</p>

<p align="center">
  <sub>Browse for free. The owner runs discovery and reviews proposals before publication.</sub>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Postgres" src="https://img.shields.io/badge/postgres-Neon-336791?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="Models" src="https://img.shields.io/badge/models-Claude%20Haiku%204.5%20%2B%20Opus%205-D97757?style=flat-square">
  <img alt="Cost per proposal, measured December 2026" src="https://img.shields.io/badge/cost%20per%20proposal-%240.08%20(Dec%202026)-16a34a?style=flat-square">
</p>

---

## How it works

The owner starts a discovery run for a field. Students browse an approved copy of the catalog
even when discovery is offline. A verified quote establishes what the paper said. Checking
whether newer work has addressed the limitation is still in development.

```mermaid
flowchart TD
    subgraph discovery["Owner · Python discovery"]
        A["Select a field and load saved phrases"] --> B["Search arXiv and check the year"]
        B --> C["Read full text and extract candidate quotes"]
        C --> D["Verify quote, title and link"]
        D --> E["Draft the idea and explain the quote"]
        E --> F["Score and queue for owner review"]
    end
    F --> G[("Neon Postgres · approved proposals")]
    G --> H["Next.js static export on Vercel"]
    subgraph student["Student · Free catalog"]
        H --> I["Browse and filter ideas"]
        I --> J["Read the proposal and check the source"]
        J --> K["Save as PDF"]
    end
    B -.-> L["Proposed · screen field relevance"]
    D -.-> M["Proposed · retrieve context and compare alternatives"]
    E -.-> N["Trial · yes or no per requirement"]
```

### Find the next ticket

Open [the ticket map](docs/diagrams/tickets.html) from a local checkout in your browser.
Start with [#66](https://github.com/deshanekanayaka/fynd/issues/66) to investigate the four
off-topic energy results. Select a ticket to see its affected steps, checks and related work.
Filter by a frame such as **7 · Deployment** to see every mapped issue in that area.

- [System design viewer](docs/diagrams/pipeline-review.html) covers the overview, database, screens and deployment. Frames 1a–1c and 5a–5c separate the current path, proposed work and errors.
- [System board](system-design.excalidraw) and [ticket decisions](docs/system-design/tickets.excalidraw) are editable in Excalidraw.
- [Design notes](docs/system-design/decisions.md) explain the alternatives and the binary judge trial.

GitHub displays HTML as source. Keep the two HTML files together and open them locally.
The map is a dated snapshot. Use [GitHub Issues](https://github.com/deshanekanayaka/fynd/issues)
for current status.

## The site

The [catalog](https://fynd-sable.vercel.app) serves static files from Vercel.
The screenshots below show the December 25 deployment.

<p align="center">
  <img src="docs/proof/public-home-page-25-dec.jpg" alt="The Fynd home page: the promise in large type, two buttons, and four real quoted sentences from papers in the corners, each with its paper and the word verified" width="49%">
  <img src="docs/proof/public-idea-page-25-dec.jpg" alt="One idea page: the title, the problem in plain words, the quoted sentence from the paper with the gap highlighted, and a card holding the field, the research area, the paper year and two actions" width="49%">
</p>

On the left, the home page. On the right, one idea, with the sentence the idea came from and the
part of it that states the gap picked out in yellow.

## Questions

<details>
<summary><b>How is this different from asking ChatGPT for a project idea?</b></summary>

Fynd keeps the source passage attached to the idea. Open the paper from the proposal
and compare the quote with its explanation. The software idea is a suggested response
to the limitation, and its value still needs investigation.
</details>

<details>
<summary><b>Where does the problem actually come from?</b></summary>

From the papers themselves. Researchers write down what they could not solve, usually in the
introduction or the conclusion. Fynd searches open-access papers from the last five years, reads
the full text, and pulls out those sentences. The writer then describes the problem in plain English.
</details>

<details>
<summary><b>Who is it for?</b></summary>

A computer science student who has to pick a final-year project and has no idea yet. Supervisors
are not users, but their expectations set the bar: a real problem, evidence behind it, and a build
that is different from what already exists.
</details>

<details>
<summary><b>What does it cost?</b></summary>

Browsing the catalog is free and always will be. One proposal cost $0.0766 in model calls on
3 December 2026, measured and not estimated, on Claude Haiku 4.5 and Claude Opus 5. Model prices
move and the models themselves get replaced, so read that figure as what it cost on that day, not
as a price list. The arithmetic is in `docs/system-design/decisions.md`, so you can redo it against
today's prices. Visitor-funded discovery with a personal model key is planned.
</details>

<details>
<summary><b>What stops it from inventing a quote or a dead link?</b></summary>

Four checks, and all four are free to run. The paper has to be recent, the quoted sentence has to
appear in the full text, the title has to match the record, and the link has to open. A failed
check throws the paper or the quote away and stores the reason, so a run can be read back later.
</details>

<details>
<summary><b>Does a person review the proposals?</b></summary>

Yes. A model scores drafts and the owner reviews queued ideas. The current threshold is
four out of ten. A trial will compare that approach with separate yes or no checks.
Automatic publication is still disabled.
</details>

## Tech stack

| Layer | Choice |
| --- | --- |
| Catalog pages | Next.js, exported as static files |
| Hosting | Vercel, serving the built folder as files |
| Pipeline | Python 3.11 or newer, psycopg |
| Database | Neon Postgres |
| Models | Claude Haiku 4.5 reads the gaps and writes the plain summary, Claude Opus 5 writes the blueprint and scores it |
| Error reports | Sentry, in the browser only, with no session recording and no visitor address |
| Tests and tooling | pytest, uv |
| Documentation | Markdown in `docs/` |
| Run screen | Planned live progress and recorded replay |

## Getting started

You need Python 3.11 or newer and a Neon Postgres database.

Install Fynd, its dependencies and its test tools. `uv sync` installs the development group, which
`uv pip install` does not.

```
uv sync
```

Create your environment file, then paste your Neon connection string into it. No connection string
and no key ever enters the repository.

```
cp .env.example .env
```

Create the twelve tables. This command is safe to run twice.

```
fynd migrate
```

Write the three launch domains, their nine seed queries (a seed query is one line of search words
for a domain) and the research domains. This command is safe to run twice, and it never switches a
dead query back on.

```
fynd seed
```

Show how many papers each full text route read, and how many no route could read.

```
fynd fetch-rate
```

Show what this month spent on paid calls, and what is left of the cap.

```
fynd spend
```

Run one real discovery for one problem domain, and keep what it finds. This is the only command
that spends money. One proposal cost $0.0766 on 3 December 2026
at that day's prices, and it stops on its own when the month reaches the cap. It needs ANTHROPIC_API_KEY in the same .env file.

```
fynd discover agriculture
```

Print every queued idea as JSON, with its judge score, the judge's reason, and the quote and paper
behind it. The review page reads this.

```
fynd queue
```

Check the promises the database keeps. The tests run against a database of their own, named by
`TEST_DATABASE_URL`, and the suite stops before the first test without it. See
[docs/how-to/run-the-tests.md](docs/how-to/run-the-tests.md) for the one command that makes that
database.

```
pytest
```

## Project layout

```
src/fynd/cli.py                  the fynd command
src/fynd/pipeline.py             one run, from the search to the written idea
src/fynd/arxiv.py                the real paper search, which asks arXiv
src/fynd/fulltext.py             the words of a paper, by one of four routes
src/fynd/checks.py               the four free checks, cheapest first
src/fynd/quotes.py               whether a quoted sentence is really in the paper
src/fynd/domains.py              the research domain each arXiv category earns
src/fynd/models.py               the paid calls, and what each one costs
src/fynd/adapters.py             what Fynd asks of the six services it does not own
src/fynd/stubs.py                fake versions of those six, so a test needs no network
src/fynd/publish.py              putting one approved idea on the website
src/fynd/cache.py                one answer kept on disk, with its rules
src/fynd/web.py                  reading one address over HTTP
src/fynd/seed.py                 the launch domains, their queries and the research domains
src/fynd/migrations/             one SQL file per migration, twelve tables in all
tests/                           the promises the code keeps
docs/PRD.md                      the product requirements
docs/CONTEXT.md                  the glossary of Fynd words
docs/code-guide.md               the rules read out of the code, each with its file
docs/system-design/decisions.md  every design decision and its cost to change
docs/system-design/method.md     how the diagram gets drawn
docs/bugs.md                     every bug that reached the code, and its lesson
system-design.excalidraw         editable overview and component diagrams
eval/golden/                     graded sets used as exams
prototype/                       the five papers the first version was tried on
```

## More detail

- [docs/PRD.md](docs/PRD.md) holds the features, the non-goals, and the requirements.
- [docs/CONTEXT.md](docs/CONTEXT.md) is the glossary. Use its words in code and in tests.
- [docs/system-design/decisions.md](docs/system-design/decisions.md) records each decision, the reason, and the cost to change it later.
- [docs/references.md](docs/references.md) lists outside projects Fynd took ideas from.
- The earlier version is archived at [fynd-v1](https://github.com/deshanekanayaka/fynd-v1).
