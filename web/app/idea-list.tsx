"use client";

/**
 * The list of ideas in one field, with the research domain filter over it.
 *
 * The filtering happens in the browser over the list the page already
 * carries, because the pages are files and a file cannot run a query.
 * (28 November)
 *
 * This stops working at a few thousand ideas, which is when the whole list
 * stops being worth sending to a phone. The launch holds four.
 */

import Link from "next/link";
import { useState } from "react";

import type { Proposal } from "@/lib/site";

const EVERY_RESEARCH_DOMAIN = "all";

export default function IdeaList({ ideas }: { ideas: Proposal[] }) {
  const [chosen, setChosen] = useState(EVERY_RESEARCH_DOMAIN);

  const researchDomains: string[] = [];
  for (const idea of ideas) {
    if (!researchDomains.includes(idea.research_domain)) {
      researchDomains.push(idea.research_domain);
    }
  }
  researchDomains.sort();

  const showing = [];
  for (const idea of ideas) {
    if (chosen === EVERY_RESEARCH_DOMAIN || idea.research_domain === chosen) {
      showing.push(idea);
    }
  }

  return (
    <>
      {/* One research domain means there is nothing to narrow, so the box
          would be a control that does nothing. */}
      {researchDomains.length > 1 && (
        <div className="filter">
          <label htmlFor="research-domain">Research domain</label>
          <select
            id="research-domain"
            value={chosen}
            onChange={(event) => setChosen(event.target.value)}
          >
            <option value={EVERY_RESEARCH_DOMAIN}>Every research domain</option>
            {researchDomains.map((name) => (
              <option value={name} key={name}>
                {name}
              </option>
            ))}
          </select>
        </div>
      )}
      {/* Read out when the number changes, so a screen reader hears the
          result of the filter instead of only the list quietly changing. */}
      <p className="count" role="status">
        {showing.length} {showing.length === 1 ? "idea" : "ideas"}
      </p>
      {showing.length === 0 ? (
        <p>No idea in this field is in that research domain.</p>
      ) : (
        <ul className="cards">
          {showing.map((idea) => (
            <li className="card" key={idea.id}>
              <h2>
                <Link href={`/proposals/${idea.id}`}>{idea.title}</Link>
              </h2>
              <p>{idea.problem}</p>
              <p className="tags">
                <span className="tag">{idea.problem_domain}</span>
                <span className="tag">{idea.research_domain}</span>
              </p>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
