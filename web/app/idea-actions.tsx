"use client";

/**
 * The two things a reader can do with one idea.
 *
 * The print button is a client one because printing is a browser action.
 * There is nothing here that stores anything about the reader.
 */

export default function IdeaActions({ paperUrl }: { paperUrl?: string }) {
  return (
    <div className="actions">
      {paperUrl !== undefined && (
        <a className="btn" href={paperUrl}>
          Open the paper
        </a>
      )}
      <button type="button" className="ghost" onClick={() => window.print()}>
        Save as PDF
      </button>
    </div>
  );
}
