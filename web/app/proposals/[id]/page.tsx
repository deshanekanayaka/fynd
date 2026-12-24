import Link from "next/link";
import { notFound } from "next/navigation";

import { fileNameFor, ideaWithId, site } from "@/lib/site";

export function generateStaticParams() {
  return site().proposals.map((idea) => ({ id: idea.id }));
}

export default async function IdeaPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const idea = ideaWithId(id);
  if (idea === undefined) {
    notFound();
  }
  return (
    <>
      <p className="crumb">
        <Link href={`/domains/${fileNameFor(idea.problem_domain)}`}>
          {idea.problem_domain}
        </Link>
      </p>
      <h1>{idea.title}</h1>
      <p className="tags">
        <span className="tag">{idea.problem_domain}</span>
        <span className="tag">{idea.research_domain}</span>
      </p>

      <h2 className="section">The problem</h2>
      <p>{idea.problem}</p>

      {/* The evidence, which is the part of the page nothing else replaces.
          Every quote carries its plain summary, because the build refuses an
          idea whose quote has none. */}
      <h2 className="section">What the paper said</h2>
      {/* Keyed by position, because two papers can carry the same sentence
          and the export holds no quote id. */}
      {idea.quotes.map((quote, position) => (
        <div key={position}>
          <blockquote>{quote.sentence}</blockquote>
          <p className="plain">In plain words: {quote.plain_summary}</p>
          <p className="paper">
            <a href={quote.paper_url}>{quote.paper_title}</a>{" "}
            <span className="quiet">({quote.paper_year})</span>
          </p>
        </div>
      ))}

      <h2 className="section">What already exists</h2>
      {idea.solutions.length === 0 ? (
        /* Said plainly rather than hidden. No solution search is asked yet,
           and an empty heading would read as "nothing exists". */
        <p className="quiet">
          Nothing was searched for yet, so this says nothing either way.
        </p>
      ) : (
        <ul className="cards">
          {idea.solutions.map((solution, position) => (
            <li className="card" key={position}>
              <a href={solution.url}>{solution.name}</a>{" "}
              <span className="quiet">({solution.kind})</span>
            </li>
          ))}
        </ul>
      )}

      <h2 className="section">How this is different</h2>
      <p>{idea.how_it_differs}</p>

      <h2 className="section">Getting started</h2>
      <p>{idea.getting_started}</p>
    </>
  );
}
