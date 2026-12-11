# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --comments`, filtering comments by `jq` and also fetching labels.
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: `gh issue close <number> --comment "..."`

Infer the repo from `git remote -v`; `gh` does this automatically when run inside a clone.

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs run through the same labels and states as issues, using the `gh pr` equivalents:

- **Read a PR**: `gh pr view <number> --comments` and `gh pr diff <number>` for the diff.
- **List external PRs for triage**: `gh pr list --state open --json number,title,body,labels,author,authorAssociation,comments` then keep only `authorAssociation` of `CONTRIBUTOR`, `FIRST_TIME_CONTRIBUTOR`, or `NONE` (drop `OWNER`/`MEMBER`/`COLLABORATOR`).
- **Comment / label / close**: `gh pr comment`, `gh pr edit --add-label`/`--remove-label`, `gh pr close`.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either: resolve with `gh pr view 42` and fall back to `gh issue view 42`.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Run `gh issue view <number> --comments`.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body. `gh issue create --label wayfinder:map`.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (`gh api` on the sub-issues endpoint). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). GitHub reports `issue_dependencies_summary.blocked_by` (open blockers only, the live gate). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Frontier query**: list the map's open children (`gh issue list --state open`, scoped to the map's sub-issues / task list), drop any with an open blocker (`issue_dependencies_summary.blocked_by > 0`, or an open issue in the `Blocked by` line) or an assignee; first in map order wins.
- **Claim**: `gh issue edit <n> --add-assignee @me`, the session's first write.
- **Resolve**: `gh issue comment <n> --body "<answer>"`, then `gh issue close <n>`, then append a context pointer (gist + link) to the map's Decisions-so-far.

## The shape of a ticket

Six sections, in this order, and nothing else. Settled 7 December 2026, after the old three
section shape proved unreadable: it put an action, a condition and a constraint on neighboring
lines of one checklist, where all three looked the same.

**Parent.** The link to the parent issue, and nothing else.

**TL;DR.** One sentence, from beginning to end, naming the real ends of the work. Say the type of
ticket in it: feature, bug fix, refactor, error handling, performance, docs or chore.

**The happy path.** Five to seven numbered checkboxes. Every line is one action that happens, in
the order it happens, written the way you would describe making a sandwich. No "if", no "unless",
no failure, no constraint. Plain words, so the line reads without knowing the schema. This list is
what to build, and there is no second list beside it.

**When it goes wrong.** One checkbox per failure. The condition first, then what happens, in one
line. For example: "arXiv has no HTML version: ask PubMed Central for the XML instead."

**What goes in, and what comes out.** A worked example, with real values. First the one thing the
step is handed, then the answers it gives, then the same example failing. Settled 11 December 2026,
in place of a rules list: a rule that must always hold belongs in `docs/system-design/decisions.md`,
and a reader of the ticket needs to see the step working instead. Lay the example out as plain
indented lines rather than prose, so the input and the answers line up and a reader takes them in
at a glance.

**Done when.** One sentence naming a state you can check by running something.

**The flow**, between the failures and the example, is optional. A ticket whose work is a loop
carries one Mermaid flowchart there, because an order a reader has to rebuild from six lines of
prose is an order a reader gets wrong. Issues 31, 32 and 33 are the examples.

**Concepts to know**, between the done-when and the notes, names what to read before you start.
Settled 11 December 2026, because Fynd is a portfolio piece and a ticket that teaches the technique
is worth more than one that only orders the work. One bullet per concept, in the order the concepts
bite, each with the standard name a practitioner uses and one line on the trap. Say "skip for now"
for the concept this ticket does not need yet, and say "no applied AI in this ticket" where that is
the truth, with the engineering concepts instead.

**Notes**, at the bottom, is optional, and holds links and outside references only. Say there
whether the example above is measured or expected, because a reader of an unbuilt ticket must
never mistake a shape for a number somebody recorded.

Plain words in the happy path, and real names in the example. A reader follows the happy path with
no knowledge of the tables, then meets `papers.full_text_source` beside the value it holds. What to
avoid is padding, repetition, and any term the project invented and never defined.

A ticket that cannot fit one happy path is more than one ticket. That is the test for splitting:
if two unrelated stories have to be told, cut it in two.
