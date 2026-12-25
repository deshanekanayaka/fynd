# The catalog pages

Three page shapes, built once into plain HTML files. The homepage lists the fields that hold at
least one published idea. A field page lists the ideas in that field, newest first. An idea page
holds the problem, the quote from the paper, the plain summary of that quote, the paper link, what
already exists, and how to start.

Nothing of Fynd stays awake. The build reads one JSON file and asks no database and no network, which
is the 28 November decision in `docs/system-design/decisions.md`.

## Build the site

Run both commands from the project root.

1. Write the data the pages are built from.

       fynd export

   On a checkout with no database, copy the example data instead. Every idea
   in it is made up.

       cp web/data/site.example.json web/data/site.json

2. Build the pages.

       cd web
       npm install
       npm run build

The files land in `web/out`. To read them, serve that folder:

    python3 -m http.server 4321 --directory out

Then open http://localhost:4321.

A plain `file://` open does not work. The links start with a slash, so they need a server or a host.

## What is where

| Path | What it holds |
| --- | --- |
| `data/site.json` | Every published idea. `fynd export` writes it, and the repository does not hold it. |
| `data/site.example.json` | Made-up data, so the build runs with no database. |
| `lib/site.ts` | Reads that file and checks its shape. The build stops if the shape drifted. |
| `app/page.tsx` | The homepage. |
| `app/domains/[domain]/page.tsx` | One page per field. |
| `app/proposals/[id]/page.tsx` | One page per idea. |
| `app/idea-list.tsx` | The list and the research domain filter, which runs in the browser. |

## The two filters

The field filter is a row of links, so it works with JavaScript turned off and the address of a
field stays something a student can share.

The research domain filter is a box that narrows the list the page already carries. No request
reaches a server, because a file cannot run a query. This stops working at a few thousand ideas.
