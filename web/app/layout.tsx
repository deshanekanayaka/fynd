import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Fynd",
  description:
    "Final-year project ideas, each one taken from a sentence in a research paper.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        {/* The first stop for a keyboard, so a reader does not tab through
            the filter to reach the list. */}
        <a className="skip" href="#main">
          Skip to the ideas
        </a>
        <main id="main" className="page">
          {children}
        </main>
      </body>
    </html>
  );
}
