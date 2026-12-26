"use client";

/**
 * The two things a reader can do with one idea.
 *
 * The print button is a client one because printing is a browser action.
 * There is nothing here that stores anything about the reader.
 *
 * The file the reader saves is named here, because the browser names a
 * printed PDF after the document's title, and every page of this site is
 * titled "Fynd". Two saved ideas would then be Fynd.pdf and Fynd (1).pdf.
 * (26 December, issue 17)
 */

export default function IdeaActions({
  fileName,
  paperUrl,
}: {
  /** What the saved file is called, without the .pdf. */
  fileName: string;
  paperUrl?: string;
}) {
  function saveAsPdf() {
    const pageTitle = document.title;
    // Put the page's own title back once the dialog closes, whether the
    // reader saved or cancelled, so the tab does not keep the file name.
    window.addEventListener("afterprint", () => {
      document.title = pageTitle;
    }, { once: true });
    document.title = fileName;
    window.print();
  }

  return (
    <div className="actions">
      {paperUrl !== undefined && (
        <a className="btn" href={paperUrl}>
          Open the paper
        </a>
      )}
      <button type="button" className="ghost" onClick={saveAsPdf}>
        Save as PDF
      </button>
    </div>
  );
}
