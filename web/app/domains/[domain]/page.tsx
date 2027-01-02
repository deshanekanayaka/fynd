import Link from "next/link";
import { notFound } from "next/navigation";

import IdeaList from "@/app/idea-list";
import { fieldNamed, fieldsWithIdeas, ideasIn } from "@/lib/site";

export function generateStaticParams() {
  return fieldsWithIdeas().map((field) => ({ domain: field.slug }));
}

/**
 * One field, and every idea inside it.
 *
 * The page opens with the field's name at display size and its two real
 * numbers, and then hands the rest to the directory. The list of other
 * fields used to sit here as a row of tags. It moved to /domains, because
 * a row that names every field is the thing that grows when the catalog
 * does, and this page should not. (1 January)
 */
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
  const ideas = ideasIn(name);

  return (
    <div className="fieldpage">
      <p className="crumb">
        <Link href="/#ideas">Ideas</Link> / {name}
      </p>

      <div className="field-title">
        <h1>{name}</h1>
      </div>

      <IdeaList ideas={ideas} />

      <p className="field-foot">
        <Link href="/domains">Every field</Link>
      </p>
    </div>
  );
}
