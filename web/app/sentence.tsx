import type { Quote } from "@/lib/site";

/**
 * The quoted sentence, with the part that names the gap marked.
 *
 * The phrase is only ever a slice of the sentence, checked when the file is
 * read, so the highlight can never cover words the authors did not write.
 * With no phrase stored, the sentence is shown plain. The pipeline does not
 * write the phrase yet, so today every sentence renders plain.
 *
 * It lives here rather than on the idea page because the band, the field
 * page and the idea page all show the same sentence, and one of them
 * marking it differently from another would be a lie about the source.
 * (1 January)
 */
export default function Sentence({ quote }: { quote: Quote }) {
  if (quote.gap_phrase === undefined) {
    return <>“{quote.sentence}”</>;
  }
  const at = quote.sentence.indexOf(quote.gap_phrase);
  return (
    <>
      “{quote.sentence.slice(0, at)}
      <mark>{quote.gap_phrase}</mark>
      {quote.sentence.slice(at + quote.gap_phrase.length)}”
    </>
  );
}
