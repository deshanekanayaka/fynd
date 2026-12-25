import Link from "next/link";

import IdeasFeed from "@/app/ideas-feed";
import LayerStack from "@/app/layer-stack";
import Practices from "@/app/practices";
import { allIdeas } from "@/lib/site";

// The four quoted sentences that sit in the corners of the hero.
const SLIPS_SHOWN = 4;

export default function Homepage() {
  const ideas = allIdeas();
  const slips = [];
  for (const idea of ideas) {
    if (slips.length === SLIPS_SHOWN) {
      break;
    }
    // One slip per idea rather than per quote, so four slips mean four
    // different papers instead of four sentences from the same one.
    const quote = idea.quotes[0];
    if (quote !== undefined) {
      slips.push({ id: idea.id, quote });
    }
  }

  return (
    <>
      <section className="hero">
          {/* The sentences a researcher published, which is the thing the
              whole product rests on. They float beside the headline on a
              wide screen and stack under the buttons on a phone. */}
          <div className="slips">
            {slips.map((slip) => (
              <figure className="slip" key={slip.id}>
                <blockquote cite={slip.quote.paper_url}>
                  “{slip.quote.sentence}”
                </blockquote>
                <figcaption className="from">
                  <a href={slip.quote.paper_url}>{slip.quote.paper_title}</a> (
                  {slip.quote.paper_year}) · <span className="pass">verified</span>
                </figcaption>
              </figure>
            ))}
          </div>
          <h1>Find a project idea from a research paper.</h1>
          <p className="promise">
            We find a real, unsolved problem inside a research paper, and hand you the
            blueprint to build the solution.
          </p>
          <div className="buttons">
            <a className="first" href="#ideas">
              Browse the ideas
            </a>
            <a className="second" href="#how-it-works">
              See a run, step by step
            </a>
          </div>
      </section>

      <div className="lightband">
        <div className="wide">
        <section className="band" id="ideas">
          <div className="band-head">
            <h2>The ideas</h2>
          </div>
          {ideas.length === 0 ? (
            <p>No idea has been published yet.</p>
          ) : (
            <IdeasFeed ideas={ideas} />
          )}
        </section>
        </div>
      </div>

      {/* The run, on its own ground, because it is the half of the product a
          visitor never sees otherwise. */}
      <section className="runband" id="how-it-works">
        <LayerStack />
        <Practices />
      </section>

      {/* What is not built yet, said plainly rather than hinted at. */}
      <section className="soon-band">
        <div className="soon">
          <article>
            <p className="tag">Coming soon</p>
            <h3>Run a search on your own topic</h3>
            <p>
              Bring your own model key, type a topic, and watch the run happen. Fynd holds
              no key after launch, so the run is paid for by you, at your provider, and the
              key is never stored.
            </p>
          </article>
          <article>
            <p className="tag">Coming soon</p>
            <h3>Fynd as a tool server</h3>
            <p>
              The three tools behind the paper search, exposed over the Model Context
              Protocol, so your own assistant can search, read and check papers the same
              way Fynd does.
            </p>
          </article>
        </div>
      </section>

      <footer className="sitefoot">
        <div className="sitefoot-inner">
          <div className="cols">
            <div>
              <span className="name">Fynd</span>
            </div>
            <div>
              <p className="kicker">Ideas</p>
              <Link href="/#ideas">All ideas</Link>
              <Link href="/#ideas">By problem domain</Link>
              <Link href="/#ideas">By research domain</Link>
            </div>
            <div>
              <p className="kicker">How it works</p>
              <Link href="/#how-it-works">The seven steps</Link>
              <Link href="/#how-it-works">The four checks</Link>
            </div>
            <div>
              <p className="kicker">Project</p>
              <a href="https://github.com/deshanekanayaka/fynd">GitHub</a>
            </div>
            <div>
              <p className="kicker">Legal</p>
              <Link href="/privacy">Privacy</Link>
              <Link href="/terms">Terms</Link>
            </div>
          </div>
          <p className="statement">Fynd</p>
        </div>
      </footer>
    </>
  );
}
