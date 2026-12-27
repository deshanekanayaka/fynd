"use client";

/**
 * The directory of published ideas: a rail of filters, then pages of twenty.
 *
 * The filtering happens in the browser over the list the page already
 * carries, because the pages are files and a file cannot run a query. Twenty
 * a page, because a catalog that keeps growing stops being readable long
 * before it stops loading. (25 December)
 *
 * This stops working at a few thousand ideas, which is when the whole list
 * stops being worth sending to a phone. A page built per filter, or a real
 * search, is the next step then.
 */

import Link from "next/link";
import { useState } from "react";

import type { Proposal } from "@/lib/site";

// How many rows one page holds.
const PAGE = 20;

// How many values a filter group shows before it hides the rest.
const SHOWN_IN_RAIL = 6;

/** The values of one field across every idea, with how many hold each. */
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

export default function IdeasFeed({ ideas }: { ideas: Proposal[] }) {
  const [fields, setFields] = useState<string[]>([]);
  const [areas, setAreas] = useState<string[]>([]);
  const [page, setPage] = useState(1);

  const fieldValues = countsOf(ideas, (idea) => idea.problem_domain);
  const areaValues = countsOf(ideas, (idea) => idea.research_domain);

  // Nothing ticked means everything, which is what a reader expects from a
  // list of filters that starts empty.
  const matching = [];
  for (const idea of ideas) {
    const fieldFits = fields.length === 0 || fields.includes(idea.problem_domain);
    const areaFits = areas.length === 0 || areas.includes(idea.research_domain);
    if (fieldFits && areaFits) {
      matching.push(idea);
    }
  }

  const pages = Math.max(1, Math.ceil(matching.length / PAGE));
  const onPage = Math.min(page, pages);
  const start = (onPage - 1) * PAGE;
  const visible = matching.slice(start, start + PAGE);

  /** Tick or untick one value, and go back to the first page. */
  function toggle(list: string[], set: (next: string[]) => void, name: string) {
    const next = list.includes(name)
      ? list.filter((held) => held !== name)
      : [...list, name];
    set(next);
    setPage(1);
  }

  const numbers = [];
  for (let number = 1; number <= pages; number++) {
    numbers.push(number);
  }

  return (
    <div className="directory">
      <aside className="rail" aria-label="Filters">
        <Group
          title="Problem domain"
          values={fieldValues}
          chosen={fields}
          onChoose={(name) => toggle(fields, setFields, name)}
        />
        <Group
          title="Research domain"
          values={areaValues}
          chosen={areas}
          onChoose={(name) => toggle(areas, setAreas, name)}
        />
        {(fields.length > 0 || areas.length > 0) && (
          <button
            type="button"
            className="clear"
            onClick={() => {
              setFields([]);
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
        <p className="count" role="status">
          {matching.length === 0
            ? "No idea matches these filters."
            : `Showing ${start + 1} to ${start + visible.length} of ${matching.length}`}
        </p>

        <ol className="feed" start={start + 1}>
          {visible.map((idea, position) => (
            <li className="entry" key={idea.id}>
              <span className="no">
                {String(start + position + 1).padStart(2, "0")}
              </span>
              <div className="entry-body">
                <h3>
                  <Link href={`/proposals/${idea.id}`}>{idea.title}</Link>
                </h3>
                <p>{idea.problem}</p>
                <p className="entry-meta">
                  <span>{idea.problem_domain}</span>
                  <span>{idea.research_domain}</span>
                  <span className="checked">quote verified</span>
                </p>
              </div>
            </li>
          ))}
        </ol>

        {pages > 1 && (
          <nav className="pages" aria-label="Pages of ideas">
            {numbers.map((number) => (
              <button
                type="button"
                key={number}
                className={`pagebtn${number === onPage ? " on" : ""}`}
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
