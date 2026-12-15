# Fynd

Fynd turns gaps in research papers into final-year project ideas.

Researchers write down what is still unsolved, usually in their own conclusions. Fynd finds those sentences, checks that each one is real, and writes each into a project brief. For example, a paper on diabetes care says that no tool predicts a patient's risk level from routine blood tests. The brief then reads: classify diabetic patients by risk level with machine learning. Beside it sit the quoted sentence, the paper link, what already exists, and how the project differs.

## How it works

One run covers one field, and it goes in this order.

1. Find papers. Open access, last five years, one field at a time.
2. Read the full text. Pull out the sentences where the authors say what is still unsolved.
3. Check the evidence. The paper is recent, the quote appears word for word, the title matches, the link opens. A failed check drops the paper or the quote, before anything paid runs.
4. Write the proposal. Search for what already exists, then write the brief and score it against the quality rules.
5. Publish. Approved briefs become static pages. Rejected ones keep their reason.

## Tech stack

| Layer | Choice |
| --- | --- |
| Catalog pages | Next.js, exported as static files |
| Hosting | Cloudflare Pages |
| Pipeline | Python 3.11 or newer, psycopg |
| Database | Neon Postgres |
| Models | Claude Haiku 4.5 reads the gaps and writes the plain summary, Claude Opus 5 writes the proposal |
| Tests and tooling | pytest, uv |
| Documentation | Markdown in `docs/` |
| Run screen | Part of the Next.js front end, reading Neon live |

## Getting started

You need Python 3.11 or newer and a Neon Postgres database.

Install Fynd, its dependencies and its test tools. `uv sync` installs the development group, which `uv pip install` does not.

```
uv sync
```

Create your environment file, then paste your Neon connection string into it. No connection string and no key ever enters the repository.

```
cp .env.example .env
```

Create the twelve tables. This command is safe to run twice.

```
fynd migrate
```

Write the three launch domains, their nine seed queries (a seed query is one line of search words for a domain) and the research domains. This command is safe to run twice, and it never switches a dead query back on.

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

Check the promises the database keeps. The tests write inside a transaction that is rolled back, so they leave nothing behind.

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
