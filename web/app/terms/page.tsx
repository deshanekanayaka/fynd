import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Terms · Fynd",
  description: "What you can expect from Fynd, and what it does not promise.",
};

export default function Terms() {
  return (
    <article className="idea-page">
      <header className="idea-head">
        <h1>Terms</h1>
      <p className="lead">
        What you can expect from Fynd, and what it does not promise. Plain words, because
        the people reading this are students under a deadline.
      </p>
      </header>

      <div className="idea-grid">
        <div className="idea-col">

      <h2 className="section" id="free">Reading is free</h2>
      <p>
        Every idea on this site is free to read, with no account and no payment. There is
        nothing to subscribe to.
      </p>

      <h2 className="section" id="words">Where the words come from</h2>
      <p>
        Each idea is built from a sentence published in an open-access research paper.
        The quoted sentence belongs to its authors and publisher, and Fynd shows a short
        quote with a link to the paper so you can read it in its place. The plain-English
        summary and the blueprint around it are written by a model and checked against
        the paper.
      </p>

      <h2 className="section" id="promise">What Fynd does not promise</h2>
      <p>
        Fynd does not promise that an idea is original, that nobody else has built it, or
        that your supervisor will accept it. It does not promise that the project fits
        your time, your modules or your skills. Use the paper as the authority, and check
        the quote yourself, which takes about a minute per idea.
      </p>

      <h2 className="section">The work is yours</h2>
      <p>
        An idea is a starting point, not a submission. If you build it, the design
        decisions, the code and the report are yours, and so is the responsibility for
        them. Tell your supervisor where the idea came from.
      </p>

      <h2 className="section" id="mistakes">Mistakes</h2>
      <p>
        Checks fail sometimes. If a quote is wrong, a link is dead or a summary says more
        than the paper does, the idea should be taken down or corrected. Report it in the
        project&rsquo;s issue tracker on GitHub.
      </p>

      <h2 className="section">Changes</h2>
      <p>
        Ideas can be added, corrected or removed at any time, and so can this page. See{" "}
        <Link href="/privacy">Privacy</Link> for what the site stores about you, which is
        nothing.
      </p>
      <p className="quiet">
        Fynd is a hobby project, and this page is a plain statement of how it works, not
        legal advice.
      </p>
        </div>

        <aside className="facts">
          <p className="kicker">On this page</p>
          <nav className="onpage">
            <a href="#free">Reading is free</a>
            <a href="#words">Where the words come from</a>
            <a href="#promise">What Fynd does not promise</a>
            <a href="#mistakes">Mistakes</a>
          </nav>
        </aside>
      </div>
    </article>
  );
}