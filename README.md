<h1 align="center">Fynd</h1>

<h3 align="center">We find a real, unsolved problem inside a research paper,<br>
and hand you the blueprint to build the solution.</h3>

<p align="center">
  A computer science student has about three weeks to get a final-year project approved.<br>
  The hard part is not the code. The hard part is finding a problem that is real, still open,<br>
  and small enough for one person to solve in six months. Researchers already wrote those<br>
  problems down, in their own papers. Fynd goes and gets them.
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
  <sub>The public catalog shows four example ideas until the first real run. Every one of them says so on the page.</sub>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Postgres" src="https://img.shields.io/badge/postgres-Neon-336791?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="Models" src="https://img.shields.io/badge/models-Claude%20Haiku%204.5%20%2B%20Opus%205-D97757?style=flat-square">
  <img alt="Cost per proposal, measured December 2026" src="https://img.shields.io/badge/cost%20per%20proposal-%240.08%20(Dec%202026)-16a34a?style=flat-square">
</p>

---

## How it works

You give Fynd a field. It comes back with project blueprints, and with a written reason for
everything it threw away on the path. Each arrow below carries what the step hands to the next one.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/how-fynd-works-dark.png">
    <img src="docs/diagrams/how-fynd-works.png" alt="One Fynd run: you pick a field, Fynd searches papers, reads the full text, finds the unsolved-problem sentences, proves each one, compares it against what exists, writes the blueprint, scores it, and publishes it" width="100%">
  </picture>
</p>

The orange steps cost money, and each one names the model that does the work. Everything else is
free, including step 4, which is why it sits before the writing step rather than after it. Fynd
never pays to write up a paper it was going to throw away.

Step 4 is the one that separates Fynd from asking a chatbot. A quoted sentence has to appear in
the paper, character for character, or the quote goes in the bin with a reason next to it.

## The site

The catalog is live at **[fynd-vert.vercel.app](https://fynd-vert.vercel.app)**. It is a folder of
files on Vercel, so it keeps serving while the database sleeps. The ideas on it today are examples,
each one labelled as an example on the page, until the first real run is published.

<p align="center">
  <img src="docs/proof/public-home-page-25-dec.jpg" alt="The Fynd home page: the promise in large type, two buttons, and four real quoted sentences from papers in the corners, each with its paper and the word verified" width="49%">
  <img src="docs/proof/public-idea-page-25-dec.jpg" alt="One idea page: the title, the problem in plain words, the quoted sentence from the paper with the gap highlighted, and a card holding the field, the research area, the paper year and two actions" width="49%">
</p>

On the left, the home page. On the right, one idea, with the sentence the idea came from and the
part of it that states the gap picked out in yellow.

## Questions

<details>
<summary><b>How is this different from asking ChatGPT for a project idea?</b></summary>

A chatbot writes an idea that sounds right. Fynd starts from a sentence a researcher published and
keeps the sentence attached to the idea. The quote has to appear in the paper, character for
character, and the link has to open, or the proposal is dropped before anyone sees it. You can
check every claim yourself in about a minute.
</details>

<details>
<summary><b>Where does the problem actually come from?</b></summary>

From the papers themselves. Researchers write down what they could not solve, usually in the
introduction or the conclusion. Fynd searches open-access papers from the last five years, reads
the full text, and pulls out those sentences. It never writes the problem itself.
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
today's prices. A student who wants a run on their own topic brings their own model key and pays
their provider directly. No money reaches the project.
</details>

<details>
<summary><b>What stops it from inventing a quote or a dead link?</b></summary>

Four checks, and all four are free to run. The paper has to be recent, the quoted sentence has to
appear in the full text, the title has to match the record, and the link has to open. A failed
check throws the paper or the quote away and stores the reason, so a run can be read back later.
</details>

<details>
<summary><b>Does a person review the proposals?</b></summary>

Not after launch. A model scores each proposal out of ten and that score is the gate. The owner
grades twenty proposals by hand once, before launch, to measure how well the score agrees with a
person. Every rejection keeps its reason.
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
| Run screen | Part of the Next.js front end, reading Neon live |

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
that spends money. It makes four paid calls per idea, which measured $0.0766 on 3 December 2026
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
system-design.excalidraw         ten numbered diagram sections
eval/golden/                     graded sets used as exams
prototype/                       the five papers the first version was tried on
```

## More detail

- [docs/PRD.md](docs/PRD.md) holds the features, the non-goals, and the requirements.
- [docs/CONTEXT.md](docs/CONTEXT.md) is the glossary. Use its words in code and in tests.
- [docs/system-design/decisions.md](docs/system-design/decisions.md) records each decision, the reason, and the cost to change it later.
- [docs/references.md](docs/references.md) lists outside projects Fynd took ideas from.
- The earlier version is archived at [fynd-v1](https://github.com/deshanekanayaka/fynd-v1).
