# A pass over every screen

Every page was opened at 1440 by 900 and at 390 by 844 on 2 January 2027.
Pages looked at: the home page, the list of every field, one field, one idea,
privacy, terms and the not-found page.

## The headline answer

You are right. This is not a vibe-coded site. None of the usual marks are
here: no purple gradient, no glow, no emoji, no glass, no floating blobs, no
bouncy motion, no invented numbers. The palette is one ramp with three meaning
colors that each hold a rule. The mono face carries data and nothing else.

So this is a polish pass, not a rescue. What follows is ordered by how much it
costs a reader, not by how easy it is to fix.

## One defect, already fixed

The idea page threw a hydration error on every load. `ReportProblem` asked
`Sentry.isInitialized()` during the render. The answer is no while the page is
built and yes in the browser. React found two different trees, and it threw
the whole report box away and rebuilt it. The question now runs after mounting, in
an effect, and both first renders agree. The console on that page is clean.

## The seven things worth changing

### 1. The not-found page is the stock one

Open any wrong address and Next.js's own page answers: `404` and `This page could not be found`. Next.js sets it in the default system font, centered in an
empty screen, with no way back. It also draws a black strip under the
navigation that no other page draws.

It is the only page on the site nobody designed. A student who mistypes an
idea address lands there.

Fix: one short page in the site's own type. The field name or the word that
failed, one line, and two links, to the ideas and to every field.

### 2. The hero spends its evidence on decoration

The four quoted sentences are the product's whole claim. On screen they are
four small rotated cards in the corners, at about 13 pixels, grey on black,
with underlined truncated paper titles. The middle of the band holds about 220
pixels of nothing between the headline and the promise.

Four things of equal weight means nothing leads. The quote, the one thing no
other product has, is the smallest text in the band.

Fix, in order of size. Close the empty middle. Give one slip more size and
weight than the other three. Drop the rotation on that one, so it reads as the
example rather than as wallpaper.

### 3. The object in the "How it works" band is unreadable

The card in the middle of that band is tilted, in perspective, at low
contrast, with its own text overlapping itself. Nothing on it reads. It
is the one bright element of the band and it currently says nothing.

Fix: flatten it until the title and the two tags read. The other way is the
same idea card the feed draws, at an angle shallow enough to read.

### 4. Tracked capitals are still on four screens

The fields band and the field directory lost theirs last week.

These did not:

- `NOT WRITTEN` on both coming-soon stops
- `BUILT` and `PLANNED` in the engineering legend
- `IDEAS`, `HOW IT WORKS`, `PROJECT` and `LEGAL` in the footer
- `THE SENTENCE THIS IDEA COMES FROM`, `THE PROBLEM`, `WHAT EXISTS TODAY` and
  the rest of the idea page's section labels

Fix: sentence case, at 0.85rem, in the quiet grey. The same change that was
made on the other two screens.

### 5. The engineering list has no column

The nine practices lean right, one step further per row, which is the ladder
and it works. The descriptions beside them move with the lean, so neither edge
of that second column lines up. Nine rows of text with no left edge and no
right edge is hard to scan.

Fix: keep the lean on the terms and pin the descriptions to one left edge.

### 6. The two actions on an idea page are the wrong way round

"Open the paper" is the black button and "Save as PDF" is the quiet one. The
requirements call the PDF "the artefact a student takes into the supervisor
meeting", and the primary journey ends with it. The paper is the proof, and
the reader checks it once.

Fix: swap them, or say out loud that the paper link is the more important
action and record why.

### 7. The footer is three quarters empty

One column now holds a single link and two hold two. The right half of the
band is empty, above a very large Fynd wordmark set in near-black on black.

Fix: fewer columns, or move the wordmark up beside them.

## Three smaller notes

The slips in the hero carry a soft shadow on a black ground. The rest of the
site builds depth from hairlines and surface steps.

The drafting-paper grid behind the engineering list is a known generated-UI
signature. It is a deliberate choice here, with a comment saying why, and this
is the one section about the drawing rather than the ideas. It stays on that
reasoning, and it is worth knowing that a reviewer will flag it.

The `arXiv cs.CL, Computation and Language` value on the idea page wraps to two
right-aligned lines under a value that does not wrap. The block reads ragged.

## What not to change

The highlighter rule, which only ever marks words the authors wrote. The green
that only ever means a check passed. The amber that only ever means designed
and not built. The mono face reserved for data. Three rules, held everywhere,
are what make this site look like one person decided it.

## Still open from last week

The yellow mark is a keyword guess, not stored data. `web/lib/site.ts:206`
falls back to `limitPhrase()` whenever no phrase is stored. No run ever
stored one. The marked span sits next to a green "Quote verified". That is a
truth question, not a design question, and it is still yours to decide.
