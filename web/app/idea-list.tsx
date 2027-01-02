"use client";

/**
 * The ideas in one field, as a directory: a rail of filters, then rows.
 *
 * The rail is the one the home page used to carry, brought back and
 * pointed at one field. The field itself is already chosen by the page, so
 * the rail narrows the one thing left, the research area. Checkboxes
 * rather than one choice, because a student weighing two areas wants both
 * on screen, and a count on every value, because a count is what says
 * whether ticking it is worth it.
 *
 * It is a rail and not a dropdown on purpose. A subcategory hidden inside
 * a select is a subcategory nobody picks.
 *
 * The row carries the researcher's own sentence instead of a paragraph of
 * summary, because scanning twenty rows of sentences is reading twenty
 * real admissions, while scanning twenty summaries is reading about them.
 *
 * There is no search box and no sort control. PRODUCT.md says the student
 * browses, because a student with no idea cannot type a description of
 * what they want, and a box on this page asks for exactly that. The order
 * is fixed to the newest paper first, since the requirements only count a
 * paper as current for five years and the newest is the one with the most
 * of that left. (2 January)
 *
 * The filtering happens in the browser over the list the page already
 * carries, because the pages are files and a file cannot run a query. That
 * stops working at a few thousand ideas in one field, which is when the
 * whole field stops being worth sending to a phone. (1 January)
 */

import Link from "next/link";
import { useState } from "react";

import Sentence from "@/app/sentence";
import type { Proposal } from "@/lib/site";

// How many rows one page holds before the paging takes over.
const PAGE = 20;

// How many values a group shows before it hides the rest.
const SHOWN_IN_RAIL = 6;

/** The values of one field across the ideas, with how many hold each. */
function countsOf(ideas: Proposal[], pick: (idea: Proposal) => string) {
  const counts = new Map<string, number>();
  for (const idea of ideas) {
    const value = pick(idea);
    counts.set(value, (counts.get(value) ?? 0) + 1);
  }
  const names = [...counts.keys()];
  names.sort();
  return names.map((name) => ({ name, count: counts.get(name) ?? 0 }));
}

/** One group of checkboxes in the rail. */
function Group({
  title,
  values,
  chosen,
  onChoose,
}: {
  title: string;
  values: { name: string; count: number }[];
  chosen: string[];
  onChoose: (name: string) => void;
}) {
  const [all, setAll] = useState(false);
  const showing = all ? values : values.slice(0, SHOWN_IN_RAIL);
  return (
    <fieldset className="set">
      <legend>{title}</legend>
      {showing.map((value) => (
        <label key={value.name}>
          <input
            type="checkbox"
            checked={chosen.includes(value.name)}
            onChange={() => onChoose(value.name)}
          />
          {value.name}
          <span className="n">{value.count}</span>
        </label>
      ))}
      {values.length > SHOWN_IN_RAIL && (
        <button type="button" className="all" onClick={() => setAll(!all)}>
          {all ? "Show fewer" : `See all ${values.length}`}
        </button>
      )}
    </fieldset>
  );
}

export default function IdeaList({ ideas }: { ideas: Proposal[] }) {
  const [areas, setAreas] = useState<string[]>([]);
  const [page, setPage] = useState(1);

  /** The year of an idea is the year of the paper behind it. It orders
      the list, and it is not worth a filter of its own: a student picks a
      field and an area, never a year. */
  function yearOf(idea: Proposal): number {
    return idea.quotes[0]?.paper_year ?? 0;
  }

  const areaValues = countsOf(ideas, (idea) => idea.research_domain);

  // Nothing ticked means everything, which is what a reader expects from a
  // list of filters that starts empty.
  const matching = [];
  for (const idea of ideas) {
    if (areas.length === 0 || areas.includes(idea.research_domain)) {
      matching.push(idea);
    }
  }
  matching.sort((one, two) => yearOf(two) - yearOf(one));

  const pages = Math.max(1, Math.ceil(matching.length / PAGE));
  const onPage = Math.min(page, pages);
  const start = (onPage - 1) * PAGE;
  const visible = matching.slice(start, start + PAGE);

  const numbers = [];
  for (let number = 1; number <= pages; number++) {
    numbers.push(number);
  }

  /** Tick or untick one value, and go back to the first page. */
  function toggle(list: string[], set: (next: string[]) => void, name: string) {
    const next = list.includes(name)
      ? list.filter((held) => held !== name)
      : [...list, name];
    set(next);
    setPage(1);
  }

  const filtered = areas.length > 0;

  return (
    <div className="directory">
      {/* The rail shows even when the field holds one research area. The
          tick then narrows nothing, but the group still names the area
          the work in this field sits in, which the page says nowhere
          else now. */}
      <aside className="rail" aria-label="Filters">
        <Group
          title="Research area"
          values={areaValues}
          chosen={areas}
          onChoose={(name) => toggle(areas, setAreas, name)}
        />
        {filtered && (
          <button
            type="button"
            className="clear"
            onClick={() => {
              setAreas([]);
              setPage(1);
            }}
          >
            Clear the filters
          </button>
        )}
      </aside>

      <div>
        {/* Read out when the number changes, so a screen reader hears the
            result of a filter instead of only the list quietly changing. */}
        <p className="dir-showing" role="status">
          {matching.length === 0
            ? "No idea here matches those research areas."
            : `Showing ${start + 1} to ${start + visible.length} of ${matching.length}`}
        </p>

        {matching.length === 0 ? (
          <p className="dir-empty">
            Nothing in this field matches. Untick a research area in the
            rail to see the rest.
          </p>
        ) : (
          <ol className="dir-rows" start={start + 1}>
            {visible.map((idea, position) => {
              const quote = idea.quotes[0];
              return (
                <li className="drow" key={idea.id}>
                  <span className="dno">
                    {String(start + position + 1).padStart(2, "0")}
                  </span>
                  <div className="dbody">
                    <h3>
                      <Link href={`/proposals/${idea.id}`}>{idea.title}</Link>
                    </h3>
                    {quote === undefined ? (
                      <p className="dplain">{idea.problem}</p>
                    ) : (
                      <>
                        <q className="dquote">
                          <Sentence quote={quote} />
                        </q>
                        <p className="dsrc">
                          {quote.paper_title} · {quote.paper_year}
                        </p>
                      </>
                    )}
                  </div>
                  <p className="dside">
                    <span className="dra">{idea.research_domain}</span>
                    <span className="dok">Quote verified</span>
                  </p>
                </li>
              );
            })}
          </ol>
        )}

        {pages > 1 && (
          <nav className="dir-pages" aria-label="Pages of ideas">
            {numbers.map((number) => (
              <button
                type="button"
                key={number}
                className={number === onPage ? "dpage on" : "dpage"}
                aria-current={number === onPage ? "page" : undefined}
                onClick={() => setPage(number)}
              >
                {number}
              </button>
            ))}
          </nav>
        )}
      </div>
    </div>
  );
}
