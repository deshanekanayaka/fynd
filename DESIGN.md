---
name: Fynd
description: A browsable catalog of final-year project ideas, each one hanging off a sentence a researcher published.
colors:
  ink: "#101521"
  quiet: "#5a6472"
  line: "#dfe3e9"
  paper: "#f3f5f7"
  card: "#ffffff"
  tint: "#e8edf3"
  link: "#1f45b8"
  deep: "#0b0b0c"
  deep-line: "#2a2b2d"
  deep-ink: "#f2f3f3"
  deep-quiet: "#a3a6a9"
  mark: "#ffd964"
  pass: "#1a7a43"
  plan-amber: "#e2a33c"
  plan-amber-text: "#8a5a0c"
  problem: "#1f45b8"
  problem-tint: "#eaf0fd"
  research: "#7a3a9e"
  research-tint: "#f5ecfa"
  statement: "#30343a"
  send-failed: "#a3261f"
typography:
  hero:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "clamp(2.4rem, 5vw, 4rem)"
    fontWeight: 700
    lineHeight: 1.03
    letterSpacing: "-0.042em"
  statement:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "clamp(4rem, 14vw, 11rem)"
    fontWeight: 700
    lineHeight: 0.82
    letterSpacing: "-0.06em"
  band-display:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "clamp(2rem, 3.4vw, 3rem)"
    lineHeight: 1.05
    letterSpacing: "-0.035em"
  soon-heading:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "2.625rem"
    lineHeight: 1.05
    letterSpacing: "-0.035em"
  row-title:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "1.6rem"
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  opening:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "1.375rem"
    lineHeight: 1.45
    letterSpacing: "-0.015em"
  quote:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "1.22rem"
    lineHeight: 1.45
    letterSpacing: "-0.015em"
  subhead:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "1.15rem"
    lineHeight: 1.3
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "1rem"
    lineHeight: 1.6
    letterSpacing: "0em"
  label:
    fontFamily: "Schibsted Grotesk, sans-serif"
    fontSize: "0.8rem"
    fontWeight: 600
    lineHeight: 1.6
    letterSpacing: "0.08em"
  mono-number:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "0.8rem"
    lineHeight: 1.6
    letterSpacing: "0em"
    fontFeature: "tabular-nums"
  mono-pill:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "0.66rem"
    lineHeight: 1.6
    letterSpacing: "0.18em"
rounded:
  check: "5px"
  control: "8px"
  field: "10px"
  card: "12px"
  panel: "14px"
  pill: "999px"
spacing:
  hair: "0.25rem"
  tight: "0.5rem"
  snug: "0.75rem"
  base: "1rem"
  roomy: "1.5rem"
  band: "2.5rem"
  stop: "3.25rem"
  deck: "5rem"
components:
  nav-bar:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0.5rem 0.5rem 0.5rem 1.4rem"
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 1.5rem"
  button-secondary:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 1.5rem"
  quote-slip:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "1rem 1.1rem"
  idea-card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "1.15rem 1.25rem"
  idea-row:
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "1.6rem 0.75rem"
  idea-row-hover:
    backgroundColor: "{colors.tint}"
  chip-problem:
    backgroundColor: "{colors.problem-tint}"
    textColor: "{colors.problem}"
    rounded: "{rounded.pill}"
    padding: "0.15rem 0.6rem"
  chip-research:
    backgroundColor: "{colors.research-tint}"
    textColor: "{colors.research}"
    rounded: "{rounded.pill}"
    padding: "0.15rem 0.6rem"
  page-button:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0.45rem 0.8rem"
  page-button-on:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  plate:
    backgroundColor: "#141416"
    textColor: "{colors.deep-ink}"
    rounded: "{rounded.card}"
    padding: "0.85rem 1.05rem"
    width: "23rem"
  unwritten-pill:
    textColor: "{colors.plan-amber-text}"
    typography: "{typography.mono-pill}"
    rounded: "{rounded.pill}"
    padding: "0.25rem 0.75rem"
---

# Design System: Fynd

## Overview

**Creative North Star: "The Marked-Up Paper"**

Fynd looks like a printed research paper that somebody read with a highlighter. The page is paper
and ink first. Three colors are allowed to carry meaning. One yellow pen mark, one green tick, and one amber
pencil line. Each one says exactly one thing. Everything else is black type, grey
type, a hairline border and white card stock.

The site runs in bands, and each band paints its own ground. The home page opens on near black. It drops to paper for the ideas, and back to near black for the
machinery. It returns to paper for the work that is not built. A band that owns its ground can change the mood without the rest of the
page changing with it. The hero does this by swapping the custom properties inside itself rather
than for the whole document, so the feed below it stays on white.

The page is light only, by decision. The comment in `globals.css` says why: a dark scheme was never
designed, and a page of quoted text reads heavier on black. The two dark bands are grounds inside a
light page, not a dark theme. Rejected on sight: gradient text, glass, chat boxes, and any fake live
counter, because the product publishes only what it can check.

**Key Characteristics:**
- Paper ground, white cards, hairline borders, no color for decoration.
- Three meaning colors. Yellow marks a quote, green marks a passed check, amber marks unbuilt work.
- Schibsted Grotesk everywhere, set tight and large, with JetBrains Mono for numbers and stop labels.
- Bands, not sections. Each band sets its own background and its own token values.
- One signature easing curve, short distances, and every motion off under reduced motion.

## Colors

Paper and ink carry the whole page, and three accents are each reserved for one fact.

### Primary
- **Ink** (#101521): all body and heading type on the light ground. It is also the primary button
  ground, the focus outline, and the rule under a band heading.
- **Paper** (#f3f5f7): the standing ground of every light band and of the coming soon band.
- **Card** (#ffffff): quote slips, idea cards, the facts panel, the navigation bar and form fields.
- **Line** (#dfe3e9): every hairline border at 1px, and the divider inside a slip.
- **Quiet** (#5a6472): secondary prose, captions, counts, section labels and the paper line.
- **Tint** (#e8edf3): the hover and focus ground of an idea row, and the hover ground of a ghost
  button.
- **Link** (#1f45b8): links in running prose only.

### Secondary, the deep ground
- **Deep** (#0b0b0c): the hero band, the run band and the page behind them.
- **Deep ink** (#f2f3f3) and **Deep quiet** (#a3a6a9): type on the deep ground.
- **Deep line** (#2a2b2d): borders, joints and the rules between checks on the deep ground.
- **Statement** (#30343a): the oversized name at the foot, dark enough to read and quiet enough not
  to compete with the links above it.

### Tertiary, the meaning colors
- **Mark yellow** (#ffd964): the highlighter.
- **Pass green** (#1a7a43): a check that passed.
- **Plan amber** (#e2a33c): work designed and not built. Used for the dashed rail, the open pins and
  the legend dot.
- **Plan amber text** (#8a5a0c): the same meaning where the amber has to be read as text. The rail
  and the pins are not text and keep the lighter value.

### Neutral filters
- **Problem blue** (#1f45b8) on **Problem tint** (#eaf0fd): the problem domain chip.
- **Research violet** (#7a3a9e) on **Research tint** (#f5ecfa): the research domain chip.
- **Send failed** (#a3261f): the only red on the site. It says a send did not go, and nothing else.

### Named Rules

**The Highlighter Rule.** Mark yellow only ever marks a sentence quoted from a paper. It appears as a `mark` background on a plate. It is also the growing band under a quoted clause,
the selection color, and the bar beside a pull quote. It never backs a button, a badge or a heading. Audit test: if a
yellow thing on screen is not a researcher's own words, it is wrong.

**The Passed Check Rule.** Pass green only ever means a check passed. It colors the word verified,
the drawn tick, the checked chip border, and the saved state of the facts button. A green thing that
does not stand for a check that ran is wrong.

**The Amber Rule.** Plan amber only ever means designed and not built. It is the dashed spine in the practices list. It is also the dashed rail and the open pins in the
coming soon band, and the planned dot in the legend. Because the meaning is already established, the coming soon band needs no label explaining
it. Amber never marks a warning, a highlight or a brand accent.

**The Band Ground Rule.** A band paints its own background and, where the ground flips, redefines
the tokens inside itself. The hero sets its own `--ink`, `--paper`, `--card`, `--line`, `--link`, `--pass` and `--mark`
locally. The components inside it then invert, and the page does not. Never
change a `:root` token to solve one band.

## Typography

**Display and body font:** Schibsted Grotesk, loaded through `next/font`. It is served from the site's
own files, so the page needs nothing from a third party to draw its headline. It is a plain grotesk
that takes hard negative tracking at large sizes without looking styled.

**Label and number font:** JetBrains Mono, exposed as `--mono`. It is used for stop numbers, the
practice term beside each stop, and the "Not written" pill. Mono here means machine-readable fact,
not code.

### Hierarchy
- **Hero** (700, clamp 2.4rem to 4rem, 1.03, -0.042em): the one headline on the home page, capped at
  17ch so it breaks over two lines.
- **Statement** (700, clamp 4rem to 11rem, 0.82, -0.06em): the name at the foot, set the size a
  printed sheet says it. Its box is shorter than the letters, so the footer's lower padding carries
  the tail of the y.
- **Band display** (clamp 2rem to 3rem, 1.05, -0.035em): the heading of the run band and of the
  idea page.
- **Soon heading** (2.625rem, 1.05, -0.035em, 16ch, balanced): one unbuilt stop. It drops to
  1.875rem below 64rem rather than being squeezed into half a column.
- **Row title** (1.6rem, 1.15, -0.03em): an idea in the feed, and the standing page h1 at 1.25
  leading.
- **Opening** (1.375rem, 1.45, -0.015em, 34ch): the sentence that opens the coming soon band.
- **Quote** (1.22rem, 1.45, -0.015em): the quoted sentence on an idea page, set upright and not
  italic, because it is evidence and not a flourish.
- **Subhead** (1.15rem, 1.3, -0.015em): a card title or a sub-band heading.
- **Body** (1rem, 1.6): prose. 1.6 is the leading a long paragraph reads at. Measures are capped per
  role: 38rem on a document page, 54ch in an idea column, 62ch in a feed row and in an unbuilt stop.
- **Label** (600, 0.8rem, 0.08em, uppercase, quiet): the small label over a part of a page. It is a
  class and not a tag. The same look is wanted on a heading and on a group label that is not one. Smaller members of the same family run at 0.75rem with 0.1em and at
  0.72rem with 0.12em.
- **Mono number** (0.8rem, tabular): the stop number beside an unbuilt item, and every row number and
  count. Numbers that sit in a column are always tabular.
- **Mono pill** (0.66rem, 0.18em, uppercase): the "Not written" pill, the only pill on the site that
  is a status and not a control.

### Named Rules

**The Tight Display Rule.** Tracking tightens as size grows and never the other way. 1rem body sits
at 0em, 1.6rem at -0.03em, 3rem at -0.035em, 4rem at -0.042em and the footer statement at -0.06em.
Small type goes the other way and opens up, to 0.08em and beyond, only when it is uppercase.

## Layout

Four container widths, each one a reading decision rather than a grid step. A document page is
38rem, because it holds one column of prose. The home page feed and the footer are 76rem, because
they hold a list. The run band, the practices list and the coming soon band share 82rem. That shared width lines the
dashed thread up with the ladder above it. An idea page is 68rem,
which is exactly its reading column plus its facts card.

Side padding is 1rem on a document page and 1.5rem on a wide band, so nothing touches the edge of a
phone screen. Vertical rhythm is set in bands, not in a scale. A band takes 4.5rem to 5.5rem of padding, and an
unbuilt stop sits 3.25rem from the last one. Groups sit 2.5rem apart. A component takes 1.5rem to
1rem inside it, and the lines of one thing sit 0.75rem to 0.25rem apart.

Breakpoints are written as max-width ceilings, because the desktop layout is the base. 72rem
collapses the three-column run band to one. 68rem collapses the idea page and moves the facts card
above the prose. 64rem straightens the leaning ladder and, in the coming soon band, pulls the thread
into the gutter and puts the stop number above its heading. 60rem collapses the directory and stops
the filter rail from sticking. 48rem narrows the row number column and drops the stop to one column.
40rem scales the plate stack down again. Two min-width rules exist: 60rem gives the hero its 92svh
height, and 75rem turns the hero into a three-column grid.

### Named Rules

**The Hero Grid Rule.** The quoted slips take the two side columns and the words take the middle
column, as real grid items. They are placed by grid and never by absolute offsets, so a quote can
never land on the headline. On a phone the slips stack under the buttons as ordinary content. They are the proof the page rests
on, so a narrow screen never drops them.

**The Derived Offset Rule.** In the coming soon band, `--thread-x`, `--col-x` and `--idx-gap` are
declared once and everything else is calculated from them. The pin offset is
`calc(var(--thread-x) - var(--col-x) - 2rem)`, so the rail, the pins and the content column cannot
drift apart when one number changes.

**The Content-Box Pseudo Rule.** `globals.css` sets `* { box-sizing: border-box }`, and the
universal selector does not reach pseudo-elements. So `.stop::before` renders 19.2px wide from a
declared 0.95rem plus 2px of border on each side, and `.soon .thread::after` renders 17.6px wide from
a declared 0.85rem. Anything that aligns to a pseudo-element adds the borders back. This cost
three review rounds. A real element such as `.soon .pin` is reached by the rule and its 1rem is the
whole width.

## Elevation & Depth

Shadows are soft, wide and almost colorless on paper, and deep and black on the deep ground. They
say a sheet is lying on another sheet. There is no shadow scale for its own sake.

**Shadow Vocabulary**
- `--shadow-card: 0 8px 20px rgba(22, 24, 27, 0.05)` on a resting card, slip or facts panel.
- `--shadow-float: 0 16px 34px rgba(22, 24, 27, 0.12)` on a slip that floats beside the hero words.
  Inside the hero these two are redefined to `0 8px 20px rgba(0,0,0,0.5)` and
  `0 18px 40px rgba(0,0,0,0.6)`.
- `0 8px 22px rgba(20, 24, 28, 0.07)` under the floating navigation bar.
- `0 24px 50px rgba(0, 0, 0, 0.55)` under a plate in the assembled stack.
- `0 26px 60px rgba(0, 0, 0, 0.7)` under a slip that is picked up by the pointer.

Real depth on this site is 3D, not shadow. The six plates of the stack sit in a 1400px perspective. They share one transform,
`rotateX(34deg) rotateZ(-22deg)`, and step 3rem down and 2.6rem toward the reader per plate. That is the only place the page leaves the flat plane.

### Named Rules

**The Picked-Up Paper Rule.** The only thing elevation is allowed to say is that a sheet was lifted.
A slip rests rotated a few degrees and, under a pointer only, straightens, rises 0.4rem, scales 1.02
and takes a deeper shadow. A tap has no hover to read, so the whole behavior sits behind
`@media (hover: hover)` or a wide min-width.

## Shapes

Radius is assigned by what a thing is, not by a size step. Anything that is pressed or chosen is a
full pill (999px): buttons, chips, tags, the navigation bar, page controls and the open pins. Sheets
of paper are 12px, which covers slips, plates, idea rows and practice stops. Panels that hold a group
of facts are 14px, which covers the idea card and the facts card. Plain controls are 8px, text fields
10px and a checkbox 5px.

Borders are 1px hairlines in `--line` on paper and `--deep-line` on the deep ground, and they group
rather than decorate. Lists have no bullets where each item already carries a border or a number. Two borders are 2px, and both carry meaning. One is the dashed amber rail and its pins. The other is
the solid border of a built stop's dot. Dashed always means not built. Solid always means built.

The one drawn texture on the site is the drafting grid behind the practices list. Four gradients at
24px and 120px make it, and a mask fades it out before it reaches the text. It is drawn in CSS, so it
costs no image and no request.

## Components

### Navigation bar
A floating pill that follows the reader down every page. White card ground, 1px hairline, full pill
radius, sticky at 0.75rem from the top, width fitted to its content and centered. It holds the
wordmark at 1.1rem with -0.03em, three links at 0.95rem, and the GitHub mark as an inline SVG at the
type's own color. On a phone the gap drops to 0.9rem and the links shrink to 0.85rem rather than hiding. A bar holding
only a name is not navigation. Hover underlines at a 0.25em offset.
Focus shows a 3px ink outline at a 2px offset.

### Buttons
Two and only two. The primary is ink ground with paper type. The secondary is card ground, ink type,
a hairline border and a very light shadow. Both are full pills at 0.85rem by 1.5rem, 1rem type at
weight 500, and both fade to 0.88 opacity on hover. Inside the facts card the same pair lifts 1px on
hover and returns to zero on press. A disabled button drops to 0.45 opacity and takes a not-allowed
cursor.

### Quote slip
The signature component. A white card at 12px radius. It holds a blockquote set upright, a divider hairline, and a caption.
The caption carries the paper title as a link, the year, and the word verified in green.
The paper title keeps the quiet color and says it is a link with a partly transparent underline. In
link blue it pulled the eye off the sentence above it. It clamps to two lines on screen
while the full title stays in the markup for a screen reader. At rest on a wide screen it is rotated
between -4deg and 3deg.

### Idea row
One idea per row in a numbered list with hairlines, not a grid of boxes. A 3rem number column in
tabular mono grey, then the title at 1.6rem, a grey summary at 62ch, and a row of chips. The whole row is the target. The title link carries an `::after` that covers the row, so a thumb
anywhere on the row opens the idea. The link still carries the name. Hover and keyboard focus both tint the
row and turn the title link blue.

### Chips
Uppercase 0.75rem pills with a hairline. The first is the problem domain in blue on blue tint. The second is the research domain in violet on
violet tint. A passed check is green with a green mixed border. Chips are never interactive.

### Cards and panels
The idea card is white at 14px with a card shadow. It holds a title link that underlines on hover,
grey body text, and a row of tags. The facts card is the same shape. On a wide screen it sticks at 6rem, level with the first heading of
the reading column. On a phone it is static, under the idea. Its
definition list puts the label left in grey and the value right, with the two domains in their own
colors.

### Form controls
A custom checkbox at 1.05rem with a 5px radius. A rotated two-sided border draws the tick. A checked
box fills with ink and fades the tick in. A select and a text field take a hairline, an 8px or 10px radius
and inherit the page font. A select is 100% of the column on a phone, up to 22rem, because a select
at its own width is too small a target. Every control shows a focus ring: 2px or 3px ink on paper,
2px deep ink on the deep ground, always at an offset.

### Plate stack
Six buttons in a 1400px perspective, 23rem wide, on dark card at 12px. Each one holds an uppercase
mono caption, a 1.05rem line, and a small grey line. The plate the reader is on lights by raising its
border to #8a8e93 and its ground to #1f2124. The stack scales to 0.74 below 64rem and 0.58 below
40rem rather than reflowing.

### Practice spine
A list of stops on the deep ground. A `--step` multiplier leans each stop 1.15rem further right than
the one above. A rounded elbow joins the two. A built stop carries a solid green dot, a planned
stop carries a dashed amber dot and drops to 0.62 opacity. A light walks down the list on a 7.7s
loop, one stop at a time, tinted green or amber by the stop's own state. The ladder straightens and
the elbows vanish below 64rem.

### Coming soon spine
The signature band, and the continuation of the practice spine on paper. A 2px dashed amber rail is
painted as a repeating gradient rather than a border, because a border cannot be drawn on over time.
It starts 90px above the band, which is five whole dashes, so the line crosses the black band's edge
instead of restarting under it. Each unbuilt stop carries an open dashed amber pin on the rail. Beside it sit a mono number, a
2.625rem heading at 16ch, a 62ch grey sentence, and an amber "Not written" pill. The
rail closes on an open dashed circle, the only part of the thread that is a shape. There is no
control in the band on purpose. Fynd has no accounts and no mailing list, so a button promises something the product refuses.

### Printed sheet
Print is a real surface here, not an afterthought. A4 portrait is forced. The browser margin is set to zero, so Fynd's own header and footer stand in
for the browser's. The body carries an 11mm white edge. Sizes are in points. The facts move above the prose by flex order. The quoted sentence becomes the largest thing after
the title, ruled top and bottom. Chrome prints a background only on request, so the highlighter
becomes a 2pt underline.
The blue and violet filter tints go to ink, because there is nothing to filter on paper. Green stays,
because it is the only check on the sheet.

## Do's and Don'ts

### Do:
- **Do** let each band paint its own ground and redefine tokens inside itself, the way `.hero` sets
  its own `--ink` and `--paper`.
- **Do** keep mark yellow for quoted sentences, pass green for checks that ran, and plan amber for
  work that is designed and not built.
- **Do** use the darker #8a5a0c when amber has to be read as text, and keep #e2a33c for lines, pins
  and dots.
- **Do** set tabular numerals on any number that sits in a column, including row numbers, counts and
  stop numbers.
- **Do** cap every measure. A document page is 38rem and an idea column is 54ch. A feed row and an
  unbuilt stop are 62ch. An opening sentence is 34ch, and a large heading is 16ch to 22ch.
- **Do** place overlapping things with grid, as the hero does with its slips, so two items can never
  land on each other.
- **Do** derive related offsets from one declared custom property, as `--thread-x` and `--col-x` do.
- **Do** add 2px of border back on each side when aligning to a pseudo-element, since
  `* { box-sizing: border-box }` does not reach them.
- **Do** put every hover behavior behind `@media (hover: hover)` or a wide min-width, and keep the
  resting state complete without it.
- **Do** leave the finished picture drawn in CSS and let a class add only the animation. A
  screenshot, a reader with JavaScript off, and a reader who asked for less motion then all see the
  whole thing.
- **Do** show a focus ring on everything interactive, at 2px or 3px with an offset.

### Don't:
- **Don't** add a dark scheme. The page declares `color-scheme: light` on purpose, because a page of
  quoted text reads heavier on black.
- **Don't** use color for decoration. Blue, violet, yellow, green, amber and the one red each carry a
  single fixed meaning.
- **Don't** use dashed strokes for anything but unbuilt work, and don't use solid for anything but
  built work.
- **Don't** introduce a third button style. The site has one ink pill and one white pill.
- **Don't** set a quoted sentence in italic. It is evidence, and it stays upright.
- **Don't** hide navigation links on a phone. Shrink the gap and the type instead.
- **Don't** drop the quoted slips on a narrow screen. They are the proof the page rests on, so they
  stack as ordinary content.
- **Don't** put a control in the coming soon band, or anywhere else it promises something the
  product cannot do.
- **Don't** ship a live counter, a fake run, or any animated number that implies work is happening
  now. The run band says it is a recording.
- **Don't** let a motion run more than once per arrival. The thread draws itself one time and then
  disconnects its observer.
