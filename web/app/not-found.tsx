import Link from "next/link";

/**
 * The page a wrong address lands on.
 *
 * Four checks run on every idea this site publishes, and the last of them
 * is "The paper is reachable. The link still opens today." A broken link
 * on Fynd's own site is that check failing, so the page says so in the
 * site's own words and marks the one that failed. It is the only place
 * outside an idea where the four checks appear. (2 January)
 */

export const metadata = {
  title: "Fynd — that link did not open",
};

export default function NotFound() {
  return (
    <div className="gone">
      <h1>That link did not open</h1>
      <p className="gone-said">
        Every idea here is published with a check that its paper still opens.
        This address did not pass the same check on our own site, which means
        the page moved, or it never existed.
      </p>

      {/* One line, in the wording of the fourth check, because that is
          the check this address failed. Two failed lines read as though
          everything broke. */}
      <ul className="gone-checks">
        <li className="fail">
          <span className="glyph" aria-hidden="true">
            ✗
          </span>
          The page is reachable
        </li>
      </ul>

      <div className="gone-ways">
        <Link className="btn" href="/domains">
          Every field
        </Link>
        <Link className="ghost" href="/">
          The home page
        </Link>
      </div>
    </div>
  );
}
