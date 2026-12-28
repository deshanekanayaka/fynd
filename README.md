<h1 align="center">Fynd</h1>

<h3 align="center">We find a real, unsolved problem inside a research paper,<br>and hand you the blueprint to build the solution.</h3>

<p align="center">
  A computer science student has about three weeks to get a final-year project approved.
  The hard part is not the code. The hard part is finding a problem that is real, still open,
  and small enough for one person to solve in six months. Researchers already wrote those
  problems down, in their own papers. Fynd goes and gets them.
</p>

<p align="center">
  <b><a href="https://fynd-sable.vercel.app">Open the catalog</a></b> &middot;
  <a href="#the-site">Screenshots</a> &middot;
  <a href="#engineering">Engineering</a> &middot;
  <a href="#faq">FAQ</a> &middot;
  <a href="#getting-started">Getting started</a> &middot;
  <a href="docs/PRD.md">Requirements</a> &middot;
  <a href="docs/system-design/decisions.md">Design decisions</a>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Postgres" src="https://img.shields.io/badge/postgres-Neon-336791?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="Models" src="https://img.shields.io/badge/models-Claude%20Haiku%204.5%20%2B%20Opus%205-D97757?style=flat-square">
  <img alt="Cost per proposal, measured December 2026" src="https://img.shields.io/badge/cost%20per%20proposal-%240.08%20(Dec%202026)-16a34a?style=flat-square">
</p>

---

<h2 id="the-site">The site</h2>

<p align="center">
  <img src="docs/proof/home-page-27-dec.jpg" alt="The Fynd home page: the headline in large type, two buttons, and four real quoted sentences from papers in the corners, each with its paper and the word verified" width="92%">
</p>

<p align="center">
  <img src="docs/proof/ideas-list-27-dec.jpg" alt="The list of ideas, with the two filters down the left and a problem domain, research domain and quote verified tag under each idea" width="49%">
  <img src="docs/proof/idea-page-27-dec.jpg" alt="One idea page: the problem in plain words, the sentence from the paper with the limit marked in yellow, and a card with the field, the research area, the paper year and the two actions" width="49%">
</p>

The home page on top. The list of ideas and one idea underneath. The yellow marks the part of
the sentence where the authors state the limit, and it fills in when you put the pointer on the
quote.

---

<h2 id="engineering">The engineering behind it</h2>

The same list the site carries, in the words the field uses. Green is running today. Amber is
designed and not built.

| | Practice | What it means here |
| --- | --- | --- |
| 🟢 | **Retrieval** | Open-access search, full text only, every answer cached on disk. |
| 🟢 | **RAG** | The model may only copy sentences out of the paper that was retrieved. |
| 🟢 | **Structured output** | A fixed answer shape per call, refused when the shape is wrong. |
| 🟢 | **Deterministic guardrails** | Four checks in plain code, and each failure is stored with its reason. |
| 🟢 | **Model routing** | A small model extracts, a strong model writes and grades. |
| 🟢 | **Cost accounting** | Every call priced: $0.0766 per idea at December 2026 prices. |
| 🟢 | **LLM as a judge** | Graded out of ten, and the score is the gate. |
| 🟠 | **Offline evals** | Twenty ideas graded by hand, and the judge measured against them. |
| 🟠 | **Semantic ranking** | Recall and nDCG measured against a graded set of papers. |
| 🟠 | **Agentic query loop** | The search reads its own results and writes a better query. |
| 🟠 | **Tracing and MCP** | Every step traced, and the three search tools served to other assistants. |

<h2 id="faq">FAQ</h2>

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

Python 3.11 or newer and a Neon Postgres database. Install, then paste your connection string
into `.env`.

```
uv sync
cp .env.example .env
```

Create the tables and write the launch domains and their seed queries. Both are safe to run twice.

```
fynd migrate
fynd seed
```

Run one discovery. This is the only command that spends money, and it needs `ANTHROPIC_API_KEY`
in the same `.env`.

```
fynd discover agriculture
```

Read the queue, the month's spend, and how many papers each full text route could read.

```
fynd queue
fynd spend
fynd fetch-rate
```

Run the tests. They need their own database, named by `TEST_DATABASE_URL`. See
[docs/how-to/run-the-tests.md](docs/how-to/run-the-tests.md).

```
pytest
```

## More detail

- [docs/PRD.md](docs/PRD.md) holds the features, the non-goals, and the requirements.
- [docs/CONTEXT.md](docs/CONTEXT.md) is the glossary. Use its words in code and in tests.
- [docs/system-design/decisions.md](docs/system-design/decisions.md) records each decision, the reason, and the cost to change it later.
- [docs/references.md](docs/references.md) lists outside projects Fynd took ideas from.
- The earlier version is archived at [fynd-v1](https://github.com/deshanekanayaka/fynd-v1).
