import Link from "next/link";
import { notFound } from "next/navigation";

import IdeaActions from "@/app/idea-actions";

import ReportProblem from "@/app/report-problem";

import { fileNameFor, ideaWithId, site, type Quote } from "@/lib/site";

export function generateStaticParams() {
  return site().proposals.map((idea) => ({ id: idea.id }));
}

/**
 * One block of prose, cut into its sentences.
 *
 * The export holds these fields as paragraphs, so the list is made here.
 * When the pipeline starts writing real lists, this goes away and the list
 * is read instead of guessed.
 */
function sentences(prose: string): string[] {
  const found = [];
  for (const piece of prose.split(/(?<=[.!?])\s+/)) {
    const trimmed = piece.trim();
    if (trimmed !== "") {
      found.push(trimmed);
    }
  }
  return found;
}

/** The day an idea was published, written the way a person says it. */
function dayOf(stamp: string): string {
  const when = new Date(stamp);
  if (Number.isNaN(when.getTime())) {
    return stamp;
  }
  return when.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

/**
 * The quoted sentence, with the part that names the gap marked.
 *
 * The phrase is only ever a slice of the sentence, checked when the file is
 * read, so the highlight can never cover words the authors did not write.
 * With no phrase stored, the sentence is shown plain.
 */
function Sentence({ quote }: { quote: Quote }) {
  if (quote.gap_phrase === undefined) {
    return <>“{quote.sentence}”</>;
  }
  const at = quote.sentence.indexOf(quote.gap_phrase);
  return (
    <>
      “{quote.sentence.slice(0, at)}
      <mark>{quote.gap_phrase}</mark>
      {quote.sentence.slice(at + quote.gap_phrase.length)}”
    </>
  );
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
  const first = idea.quotes[0];
  const rest = idea.quotes.slice(1);

  return (
    <article className="idea-page">
      <header className="idea-head">
        <p className="crumb">
          <Link href="/#ideas">Ideas</Link> /{" "}
          <Link href={`/domains/${fileNameFor(idea.problem_domain)}`}>
            {idea.problem_domain}
          </Link>
        </p>
        <h1>{idea.title}</h1>
      </header>

      <div className="idea-grid">
        {/* One reading column. The sections are a chain of reasoning, so the
            eye goes straight down rather than across. */}
        <div className="idea-col">
          <h2 className="section">The problem</h2>
          <p>{idea.problem}</p>

          {first !== undefined && (
            <>
              <h2 className="section">The sentence behind it</h2>
              <blockquote className="gap">
                <Sentence quote={first} />
              </blockquote>
              <p className="paper">
                <a href={first.paper_url}>{first.paper_title}</a>{" "}
                <span className="quiet">({first.paper_year})</span>
              </p>
              <p className="plain">In plain words: {first.plain_summary}</p>
            </>
          )}

          <h2 className="section">What exists today</h2>
          {idea.solutions.length === 0 ? (
            /* Said plainly rather than hidden. No solution search is asked
               yet, and an empty heading would read as "nothing exists". */
            <p className="quiet">
              Nothing was searched for yet, so this says nothing either way.
            </p>
          ) : (
            <table className="exists">
              <tbody>
                {idea.solutions.map((solution, position) => (
                  <tr key={position}>
                    <td>
                      <a href={solution.url}>{solution.name}</a>
                    </td>
                    <td className="quiet">{solution.kind}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          <h2 className="section">How yours differs</h2>
          <ul className="points">
            {sentences(idea.how_it_differs).map((point) => (
              <li key={point}>{point}</li>
            ))}
          </ul>

          <h2 className="section">Where to start</h2>
          <ol className="points steps">
            {sentences(idea.getting_started).map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>

        {/* The card holds what the tags above do not: the paper itself, when
            it was last checked, and what you can do with the idea. */}
        <aside className="facts">
          <dl>
            <dt>Field</dt>
            <dd>{idea.problem_domain}</dd>
            <dt>Research area</dt>
            {/* The shelf is the heading and arXiv's own label sits under it,
                so the familiar word can never hide what the paper really is.
                The code alone is shown when fynd.domains holds no row for it,
                because the code is true and the name would be a guess. */}
            <dd>
              {idea.research_domain}
              {idea.arxiv_category !== undefined && (
                <span className="arxiv quiet">
                  arXiv {idea.arxiv_category}
                  {idea.arxiv_category_name !== undefined &&
                    `, ${idea.arxiv_category_name}`}
                </span>
              )}
            </dd>
            {first !== undefined && (
              <>
                <dt>Paper</dt>
                <dd>{first.paper_year}</dd>
              </>
            )}
            <dt>Quote</dt>
            <dd className="checked-word">verified</dd>
            <dt>Published</dt>
            <dd>{dayOf(idea.published_at)}</dd>
          </dl>
          <IdeaActions
            fileName={`fynd-${fileNameFor(idea.title)}`}
            paperUrl={first?.paper_url}
          />
          {/* A reader who spots a wrong idea has to be able to say so here,
              where the idea is, rather than find the issue tracker. */}
          <ReportProblem ideaId={idea.id} title={idea.title} />
        </aside>
      </div>

      {rest.length > 0 && (
        <section className="more-quotes">
          <h2 className="section">The other sentences this idea rests on</h2>
          {/* Keyed by position, because two papers can carry the same
              sentence and the export holds no quote id. */}
          {rest.map((quote, position) => (
            <div key={position}>
              <blockquote className="gap">
                <Sentence quote={quote} />
              </blockquote>
              <p className="paper">
                <a href={quote.paper_url}>{quote.paper_title}</a>{" "}
                <span className="quiet">({quote.paper_year})</span>
              </p>
              <p className="plain">In plain words: {quote.plain_summary}</p>
            </div>
          ))}
        </section>
      )}
    </article>
  );
}
