import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Privacy · Fynd",
  description: "What Fynd stores about you, in plain words. The answer is nothing.",
};

export default function Privacy() {
  return (
    <article className="idea-page">
      <header className="idea-head">
        <h1>Privacy</h1>
      <p className="lead">
        This page says what actually happens when you read Fynd. It is written in plain
        words rather than legal ones, and it is short because the site does very little.
      </p>
      </header>

      <div className="idea-grid">
        <div className="idea-col">

      <h2 className="section" id="stores">What Fynd stores about you</h2>
      <p>
        Nothing. There is no account, no sign-in and no form. Fynd asks you for no name,
        no email address and no payment details, so it holds none.
      </p>

      <h2 className="section" id="cookies">Cookies</h2>
      <p>
        Fynd sets no cookies and counts no visitors. There is no analytics product
        here, and nothing follows you between pages or between visits. The one thing
        the site does send is described under error reports below. If anything else
        changes, this page changes first.
      </p>

      <h2 className="section" id="errors">Error reports</h2>
      <p>
        When a page breaks in your browser, Fynd sends a report to Sentry, which is an
        error reporting service. The report holds what broke, the page address and the
        browser version. It does not hold your network address, because that is switched
        off, and there is no recording of your screen or your clicks. One page view in
        ten also sends how long the page took to load, with nothing in it that names a
        visitor.
      </p>

      <h2 className="section" id="reports">When you tell us an idea is wrong</h2>
      <p>
        Every idea page asks whether the idea looks right. Your answer goes to the same
        error reporting service, with the tick boxes you chose, anything you typed in the
        box, and which idea it was about. It does not ask for your name or your email
        address and it does not hold your network address, so the report says what is
        wrong with the idea and nothing about you.
      </p>

      <h2 className="section" id="host">What the host sees</h2>
      <p>
        The pages are files served by a hosting company. Like every web host, it sees the
        ordinary request information a browser sends, which includes your network address
        and the page you asked for. Fynd does not read those logs to build a picture of
        any visitor, and it cannot link them to a person, because it holds no accounts.
      </p>

      <h2 className="section" id="links">Links to other sites</h2>
      <p>
        Every idea links to the research paper it came from. Those links go to other
        websites, such as arXiv, and once you are there you are reading their site under
        their rules, not this one.
      </p>

      <h2 className="section">Changes and questions</h2>
      <p>
        If this page changes, the change is visible in the project history, which is
        public. Questions go in the project&rsquo;s issue tracker on GitHub.
      </p>
      <p className="quiet">
        Fynd is a hobby project, and this page is a plain description of how it works,
        not legal advice.
      </p>
        </div>

        <aside className="facts">
          <p className="kicker">On this page</p>
          <nav className="onpage">
            <a href="#stores">What Fynd stores</a>
            <a href="#cookies">Cookies</a>
            <a href="#host">What the host sees</a>
            <a href="#links">Links to other sites</a>
          </nav>
        </aside>
      </div>
    </article>
  );
}