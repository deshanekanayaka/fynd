# The ideas page: design brief

This brief is for discussion. No code is written from it until you say yes.
It is not a direction contract and it changes nothing in `web/`.

Throughout, "field" means the problem domain, which is the name the PRD uses.

## 1. Job and audience

A final-year computer science student with no idea arrives. The student has
about three weeks to get a project approved. The job of this page is to let
that student reach a handful of defensible ideas in a few minutes. The second
job is to let the student start a run for a topic the catalog does not hold.

Mode: Operate. The student works this page. Scanning, filtering and counting
lead. Because the home page already made the case, this page does not need to
persuade anyone.

## 2. Outcome and proof

The primary action is to open one idea. The secondary action is to start a run
with the student's own model key.

Success means a student lands on the page, picks a field, reads a few entries
and opens one. No wall of two hundred rows stands in the way.

The proof is the same proof the rest of the site carries. Every entry shows
the problem in plain words and the two domain tags. Every entry also shows the
mark that says the quote was checked against the paper.

## 3. Selected direction

The structure is the one you described. It is the lead card of the second
hand, "The grid folds into the rail".

- The page lands on the field grid. Ten rounded tiles, one per field, as in
  your drawing.
- A click on a tile folds the grid down into the left rail. The same ten
  fields become ten counted rows there, with the chosen one ticked. The list
  of ideas fills the rest of the width.
- A "show all ten" control unfolds the grid again.
- The black run strip stays at the top in both states. It holds the topic box,
  the key field and the run button. It is the only black band on the page.

The signature move is the fold. The ten fields are one object at two sizes, so
the student never loses the thing they just chose from.

## 4. Scope and boundaries

In scope: one new route for the page. On it, the field grid, the fold, the
rail, and the list with its paging. Also the run strip at rest.

Out of scope for this build: the run itself. The strip accepts a topic and a
key, and it states what a run costs. The run is still not written, and nothing
on this page must claim that it works.

Untouched: the home page's hero, the run band, the coming soon band, the idea
page at `/proposals/[id]`, and the site's visual system in `globals.css`.

Anti-goals: no account, no saved shortlist, no difficulty label, and no second
black band competing with the strip.

## 5. States and ranges

Fields: 2 now, 10 planned, and the grid breaks at about 16 tiles.

Ideas: 4 now, a few hundred planned, and the page breaks at a few thousand.

Ideas in one field: 4 now, 9 to 34 planned, and the list breaks at a field of 1.

At a few thousand ideas the whole list stops being worth sending to a phone.
That is the point where a page built per field, or a real search, replaces the
browser-side filtering.

The build must carry these states:

- the resting grid
- a field chosen
- two filters chosen at once
- a filter combination that matches nothing
- a field with fewer than ten ideas
- the strip before a run

The PRD sets a rule for a thin field. If a field holds ten ideas or fewer, the
page marks it thin and offers the run there first.

## 6. Interaction and layout

Reading order at the top is the navigation, then the strip, then the fields,
then the list.

The rail holds the ten fields above the research areas. The field is the
browse unit, and the research area narrows it.

On a phone the rail becomes a row of chips that scrolls sideways above the
list. The grid becomes two tiles across. The strip stacks to three rows.

The fold is one animated move. If the reader asked for less motion, the page
skips it. That is the rule the rest of the site already follows.

The count of matching ideas is read out on every change, as `ideas-feed.tsx`
does today.

## 7. Constraints and open decisions

Constraints: WCAG 2.2 AA, light theme only, no account, and a static export.
Because the export has no server, the filtering happens in the browser over
the list the page carries. The build reads `web/data/site.json`.

Open decisions, for you:

1. The route. Use `/ideas`, or keep the existing `/domains/[domain]` pages and
   let the fold push a URL so a field can be linked to.
2. What the tiles carry. Your drawing shows the field name alone. The catalog
   also holds a count, and the page can carry one sentence per field. Pick
   name only, name and count, or name, count and a sentence.
3. What happens to `/domains/[domain]`, which exists today. Keep it, redirect
   it to the new page, or let the new page replace it.
4. Whether the home page's sample of a few ideas links here or to a field.
