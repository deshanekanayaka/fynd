import Link from "next/link";
import { notFound } from "next/navigation";

import IdeaList from "@/app/idea-list";
import { fieldNamed, fieldsWithIdeas, ideasIn } from "@/lib/site";

export function generateStaticParams() {
  return fieldsWithIdeas().map((field) => ({ domain: field.slug }));
}

export default async function FieldPage({
  params,
}: {
  params: Promise<{ domain: string }>;
}) {
  const { domain } = await params;
  const name = fieldNamed(domain);
  if (name === undefined) {
    notFound();
  }
  const fields = fieldsWithIdeas();
  return (
    <div className="page">
      <p className="crumb">
        <Link href="/">All fields</Link>
      </p>
      <h1>{name}</h1>
      {/* The problem domain filter is a list of links and not a box. A link
          works with no JavaScript, and it keeps the address of a field
          something a student can share. */}
      <p className="section" id="fields-heading">
        Field
      </p>
      <nav aria-labelledby="fields-heading">
        <p className="tags">
          {fields.map((field) =>
            field.name === name ? (
              <span className="tag" key={field.slug} aria-current="page">
                {field.name}
              </span>
            ) : (
              <Link className="tag" href={`/domains/${field.slug}`} key={field.slug}>
                {field.name}
              </Link>
            ),
          )}
        </p>
      </nav>
      <IdeaList ideas={ideasIn(name)} />
    </div>
  );
}
