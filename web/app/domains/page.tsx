import Link from "next/link";

import Sentence from "@/app/sentence";
import { fieldsWithIdeas, firstQuoteIn } from "@/lib/site";

/**
 * Every field, with how many ideas each one holds.
 *
 * The home page names six fields. This page names all of them, which is
 * what keeps the home page from growing when a field is added.
 *
 * It carries the same sentence per field that the band does, because this
 * page is the full version of that band and it would be strange for the
 * longer list to say less. The old version showed a name and a number and
 * nothing else, in a reading column a third of the screen wide. (1 Jan)
 */

export const metadata = {
  title: "Fynd — every field",
};

// The same rule the band uses: a field at or below this many ideas is thin.
const THIN = 10;

export default function FieldsPage() {
  const fields = fieldsWithIdeas();

  let ideas = 0;
  for (const field of fields) {
    ideas += field.count;
  }

  return (
    <div className="indexpage">
      <p className="crumb">
        <Link href="/">Home</Link>
      </p>

      <div className="index-head">
        <h1>Every field</h1>
        <p>
          {ideas} {ideas === 1 ? "idea" : "ideas"} across {fields.length}{" "}
          {fields.length === 1 ? "field" : "fields"}, with one sentence from
          each to show what the work in it looks like.
        </p>
      </div>

      <ul className="field-index">
        {fields.map((field) => {
          const quote = firstQuoteIn(field.name);
          return (
            <li key={field.slug}>
              <Link href={`/domains/${field.slug}`}>
                <span className="fi-name">{field.name}</span>
                <span className="fi-said">
                  {quote !== undefined && (
                    <>
                      <q>
                        <Sentence quote={quote} />
                      </q>
                      <span className="fi-src">
                        {quote.paper_title}, {quote.paper_year}
                      </span>
                    </>
                  )}
                </span>
                <span className="fi-count">
                  <b>{field.count}</b>
                  {field.count <= THIN && <em>thin</em>}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>

      <p className="index-foot">
        A field marked thin holds ten ideas or fewer. It is the first place a
        run of your own would go.
      </p>
    </div>
  );
}
