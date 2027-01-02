/**
 * The fields, in place of the whole catalog.
 *
 * The home page used to carry every published idea. That worked with four
 * ideas in two fields and stops working at thirty fields, because the page
 * then grows every time the catalog does. This band advertises the catalog
 * instead of holding it, and its height is the same at two fields as at
 * thirty: it names the first six and sends the rest to the list of all
 * fields.
 *
 * Every tile carries the two things other catalogs give a reader before
 * they enter a category. A count, which says whether the field is worth
 * entering. And one real sentence from a paper inside it, which says what
 * kind of problem lives there. Notion shows four of its 348 categories with
 * a count on each, and GitHub gives each topic one sentence and nothing
 * else. The sentence here is a quote rather than a description, because a
 * quote is the thing this product has that the others do not.
 *
 * It is a server component. Nothing here needs the browser, and a list of
 * links works with no JavaScript, which is also what keeps each field's
 * address something a student can paste to a supervisor. (1 January)
 */

import Link from "next/link";

import Sentence from "@/app/sentence";
import { fieldsWithIdeas, ideasIn, type Quote } from "@/lib/site";

// How many fields the band names before it sends the reader to the full
// list. Six fills two rows of three, and a seventh would start a third row
// and make the home page taller.
const NAMED_IN_BAND = 6;

// At or below this many ideas a field is thin, which is the rule in the
// requirements: a thin field is the one that most needs a run of its own.
const THIN = 10;

/**
 * One quoted sentence to stand for a field.
 *
 * The first idea's opening quote, because that is the one the rest of the
 * site treats as the idea's own sentence. A field whose ideas carry no
 * quote shows none rather than borrowing one from another field.
 */
function sentenceFor(field: string): Quote | undefined {
  for (const idea of ideasIn(field)) {
    const quote = idea.quotes[0];
    if (quote !== undefined) {
      return quote;
    }
  }
  return undefined;
}

export default function FieldsBand() {
  const fields = fieldsWithIdeas();

  let ideas = 0;
  for (const field of fields) {
    ideas += field.count;
  }

  const named = [];
  for (const field of fields.slice(0, NAMED_IN_BAND)) {
    named.push({ ...field, quote: sentenceFor(field.name) });
  }

  return (
    <section className="fields-band" id="ideas">
      <div className="fields-wide">
        <div className="fields-top">
          <div>
            <h2>Ideas</h2>
            <p>
              {ideas} {ideas === 1 ? "idea" : "ideas"} in {fields.length}{" "}
              {fields.length === 1 ? "field" : "fields"}, each one taken from a
              sentence a researcher published.
            </p>
          </div>
          <Link className="fields-all" href="/domains">
            {fields.length > NAMED_IN_BAND
              ? `Browse all ${fields.length} fields`
              : "Browse every field"}
          </Link>
        </div>

        <ul className="fields-tiles">
          {named.map((field) => (
            <li key={field.slug}>
              <Link
                className={field.count <= THIN ? "ftile thin" : "ftile"}
                href={`/domains/${field.slug}`}
              >
                <span className="ftile-head">
                  <span className="fname">{field.name}</span>
                  <span className="ftally">{field.count}</span>
                </span>
                {field.quote !== undefined && (
                  <>
                    <q>
                      <Sentence quote={field.quote} />
                    </q>
                    <span className="fsrc">
                      {field.quote.paper_title}, {field.quote.paper_year}
                    </span>
                  </>
                )}
                {field.count <= THIN && <span className="fthin">Thin field</span>}
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
