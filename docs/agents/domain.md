# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`docs/CONTEXT.md`**: the glossary of Fynd words. This repo keeps it under `docs/`, not at the root.
- **`docs/system-design/decisions.md`**: every design decision, newest first, each with the question, the answer, and what it costs to change later. This file does the job ADRs do in other repos.
- **`docs/PRD.md`**: the product requirements, including the non-goals.
- **`docs/adr/`**: does not exist yet. If it appears later, read the ADRs that touch the area you are about to work in.

If any of these files do not exist, **proceed silently**. Do not flag their absence; do not suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

Single-context repo.

```
/
├── AGENTS.md
├── CLAUDE.md
├── docs/
│   ├── CONTEXT.md              ← the glossary
│   ├── PRD.md                  ← product requirements
│   ├── references.md           ← outside projects this repo borrowed from
│   ├── target-skills.md        ← the skills the owner's target job adverts ask for
│   ├── retrieval-set-grading-rule.md  ← how a paper in the graded set is graded
│   ├── agents/                 ← this folder
│   ├── reference/              ← saved source material
│   ├── research/               ← read notes on an outside project, with citations
│   └── system-design/
│   ├── bugs.md                 ← every bug that reached the code, and its lesson
│       ├── decisions.md        ← design decisions, newest first
│       ├── how-to-design-a-ticket.md  ← the method the ticket board follows
│       ├── tickets.excalidraw   ← one section per ticket, options and the choice
│       ├── method.md
│       ├── journeys.md
├── system-design.excalidraw    ← ten numbered diagram sections, with a reading guide at the end of docs/system-design/method.md
├── src/fynd/                   ← the fynd command, its adapters and its migrations
├── tests/                      ← the promises the code keeps
└── eval/golden/                ← graded sets the pipeline is measured against
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `docs/CONTEXT.md`. Do not drift to synonyms the glossary explicitly avoids.

Two terms this project retired, as examples: "category" is now "problem domain", and "objective signals" is dropped entirely.

If the concept you need is not in the glossary yet, that is a signal: either you are inventing language the project does not use (reconsider) or there is a real gap (note it for `/domain-modeling`).

## Flag decision conflicts

If your output contradicts an entry in `docs/system-design/decisions.md`, surface it explicitly rather than silently overriding:

> _Contradicts the 2026-11-27 entry "The publish path, and why Neon is written first", but worth reopening because..._
