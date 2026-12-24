import Link from "next/link";

import { fieldsWithIdeas } from "@/lib/site";

export default function Homepage() {
  const fields = fieldsWithIdeas();
  return (
    <>
      <h1>Final-year project ideas</h1>
      <p className="lead">
        Every idea here comes from a sentence in a research paper that says what
        is still missing. Pick a field to read the ideas in it.
      </p>
      {fields.length === 0 ? (
        <p>No idea has been published yet.</p>
      ) : (
        <ul className="cards">
          {fields.map((field) => (
            <li className="card" key={field.slug}>
              <h2>
                <Link href={`/domains/${field.slug}`}>{field.name}</Link>
              </h2>
              <p>
                {field.count} {field.count === 1 ? "idea" : "ideas"}
              </p>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
