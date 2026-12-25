---
version: 1
slug: "web-app-page-tsx"
primary_target: "web/app/page.tsx"
related_targets: ["web/app/globals.css","web/app/layout.tsx"]
---

# Fynd home page

**Scope:** `web/app/page.tsx`, `web/app/globals.css`, `web/app/layout.tsx`. The field page and the
idea page keep their routes. They inherit the system this page sets.

**Mode:** Persuade.

**Audience and job:** a final-year computer science student with no idea. They have about three
weeks to get one approved. The job on this page is to believe the ideas are real and checkable, and
to open one.

**Proof on hand:** no real published proposals yet. Example ideas, authored at full fidelity and
labeled as examples on the page. The real measured numbers stand, such as $0.0766 per idea.

**Constraints:** static export, and the build reads `web/data/site.json`. No account. WCAG 2.2 AA.
Keyboard order and the skip link are preserved. Desktop first, with a working phone layout.

**Pinned by the user (24 Dec 2026):** the modern product-page convention, played straight. The craft
bar is semiotic.com, getpitchpal.com and tolans.com. A floating pill navigation bar. A centred
headline, the README promise under it, and two buttons. No large wordmark, because the brand is not
established. Navigation: Ideas, How it works, GitHub, and a dark "Browse the ideas" button.

## Direction contract

**THESIS:** The page shows the researcher's own sentence before it asks for anything. The visitor
sees the evidence rather than a claim about it. It refuses the category's dark gradient and its chat
box, because a student with no idea cannot describe one.

**OWN-WORLD:** Warm paper ground (#f4f3ee) with white cards, ink #15171a, grey #6b7177. One yellow
highlighter (#ffd964) only ever marks a quoted gap. One green (#1f8a4c) only ever means a check
passed. Schibsted Grotesk throughout, with tight negative tracking on the display line. Rounded
cards with a soft offset shadow, full pill controls, and hairline borders. No gradient text, and no
glass.

**STORY:** The visitor reads one promise. They see four real quoted sentences, each with the missing
bit highlighted and the word verified in green. They understand that every idea hangs off a
published sentence. They press Browse the ideas and reach the feed.

**FIRST VIEWPORT:** A pill navigation bar floats at the top centre. The centred headline "Find a
project you can defend." runs at 72px over two lines. The README promise sits under it at 20px. Two
pill buttons follow, a dark primary "Browse the ideas" and a white secondary "See how one run
works". Four quote slips float in the band beside and below the buttons, rotated a few degrees, and
they never cross the headline. Three example idea cards close the viewport, each labeled as an
example.

**FORM:** The standing exit, which is the category standard played straight. The user took it in
their own words, with three named reference sites. It was the canon card of the direction round, not
a dealt one. seed:130a536161248339.

**FINISH:** unreviewed and undocumented is unfinished; this build ends with the finish review, the
verdict, DESIGN.md, and every shipping raster carrying its provenance

## Open decisions

- FR34, the shape of the input above the feed, stays open. This page ships with no text box.
- The "How it works" and "Ideas" links are anchors on this page until those sections exist.
