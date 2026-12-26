import type { Metadata } from "next";
import { Schibsted_Grotesk } from "next/font/google";
import Link from "next/link";

import "./globals.css";

// Served from this site's own files rather than a font host, so the page
// needs nothing from a third party to draw its own headline.
const grotesk = Schibsted_Grotesk({
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "Fynd",
  description:
    "Final-year project ideas, each one taken from a sentence in a research paper.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={grotesk.className}>
      <body>
        {/* The first stop for a keyboard, so a reader does not tab through
            the navigation to reach the ideas. */}
        <a className="skip" href="#main">
          Skip to the ideas
        </a>
        <nav className="bar" aria-label="Site">
          <Link className="wordmark" href="/">
            Fynd
          </Link>
          <span className="links">
            <Link href="/#ideas">Ideas</Link>
            <Link href="/#how-it-works">How it works</Link>
            <a className="gh" href="https://github.com/deshanekanayaka/fynd">
              <svg viewBox="0 0 16 16" aria-hidden="true">
                <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.42 7.42 0 0 1 2-.27c.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
              </svg>
              GitHub
            </a>
          </span>
        </nav>
        {/* Printed pages only. The browser's own header and footer are off,
            because they carry a date and a localhost address that mean
            nothing to a student reading the sheet. */}
        <p className="printmark top">Fynd</p>
        <main id="main">{children}</main>
        <p className="printmark bottom">
          Every idea comes from a sentence in a published paper.
          github.com/deshanekanayaka/fynd
        </p>
      </body>
    </html>
  );
}
