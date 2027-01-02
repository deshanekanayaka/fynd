/**
 * Reading the one JSON file the pages are built from, and checking its shape.
 *
 * The check is here and not in the pages, because this file is the agreement
 * between the pipeline and the pages. A renamed field has to stop the build
 * rather than reach a reader as an empty box. (28 November)
 */
import fs from "node:fs";
import path from "node:path";

// Beside this file rather than imported, so that `fynd export` can overwrite
// it between two builds without anything being rebuilt from a cached copy.
const SITE_JSON = path.join(process.cwd(), "data", "site.json");

// What the build says when the file is not there. It names the command,
// because an empty site is the one thing the build must never produce
// quietly.
const MISSING_FILE =
  `There is no ${SITE_JSON}. Run \`fynd export\` from the project root to ` +
  `write it, then build again.`;

export type Quote = {
  sentence: string;
  /**
   * The part of the sentence that names the gap, for the highlight.
   *
   * Optional, because the pipeline does not write it yet. It is only kept
   * when it really is part of the sentence, so the highlight can never mark
   * words the authors did not write.
   */
  gap_phrase?: string;
  plain_summary: string;
  paper_title: string;
  paper_url: string;
  paper_year: number;
};

export type Solution = {
  name: string;
  url: string;
  kind: string;
};

export type Proposal = {
  id: string;
  published_at: string;
  title: string;
  problem: string;
  how_it_differs: string;
  getting_started: string;
  problem_domain: string;
  research_domain: string;
  /**
   * The paper's own arXiv category, for example "cs.CL".
   *
   * Optional, because a paper from a source that publishes no taxonomy
   * carries none, and because every file exported before 25 December holds
   * neither this nor the name below. The page prints the shelf alone then.
   */
  arxiv_category?: string;
  /** arXiv's own words for that code, for example "Computation and Language". */
  arxiv_category_name?: string;
  quotes: Quote[];
  solutions: Solution[];
};

export type Site = {
  proposals: Proposal[];
  domains: string[];
};

/**
 * Read one entry that must be an object, which is every record in the file.
 *
 * A null or a bare number here would otherwise reach the readers below and
 * throw a TypeError, which says nothing about the file. This file can be
 * written by hand, so a wrong entry has to arrive as a named reason.
 */
function holderAt(value: unknown, where: string): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new Error(`${where} is not an idea, a quote or a solution.`);
  }
  return value as Record<string, unknown>;
}

/** Read one field that must be a string with something in it. */
function text(holder: Record<string, unknown>, field: string, where: string): string {
  const value = holder[field];
  if (typeof value !== "string" || value.trim() === "") {
    throw new Error(
      `${where} has no ${field}. The export and the pages disagree about the ` +
        `shape of an idea, so nothing is built.`,
    );
  }
  return value;
}

/** Read one field that must be a whole number, such as a year. */
function count(holder: Record<string, unknown>, field: string, where: string): number {
  const value = holder[field];
  if (typeof value !== "number" || !Number.isInteger(value)) {
    throw new Error(`${where} has no ${field}, or it is not a whole number.`);
  }
  return value;
}

/**
 * Read one field that may be absent, which is how an unproven fact arrives.
 *
 * The export leaves a field out rather than writing it empty, so an absent
 * field and an empty one mean the same thing here: nothing to print.
 */
function maybeText(holder: Record<string, unknown>, field: string): string | undefined {
  const value = holder[field];
  return typeof value === "string" && value.trim() !== "" ? value : undefined;
}

/** Read one field that must be a list. */
function list(holder: Record<string, unknown>, field: string, where: string): unknown[] {
  const value = holder[field];
  if (!Array.isArray(value)) {
    throw new Error(`${where} has no ${field} list.`);
  }
  return value;
}

// The words that nearly always open the part of a sentence where an author
// admits a limit. Ordered longest first, so "have not been" wins over "not".
const LIMIT_WORDS = [
  "have not been",
  "has not been",
  "remains unclear",
  "is restricted to",
  "are restricted to",
  "is limited to",
  "are limited to",
  "was limited to",
  "were limited to",
  "do not",
  "does not",
  "did not",
  "cannot",
  "can not",
  "unable to",
  "fails to",
  "fail to",
  "no public",
  "only",
];

// How much of a sentence the highlight may cover before it stops being a
// highlight. Past this, the phrase is cut at its first comma.
const LONGEST_MARK = 60;

/**
 * Work out which part of a sentence names the limit, when nothing stored says.
 *
 * The answer is always a slice of the sentence the authors wrote, never new
 * words, so the worst this can do is emphasise the wrong half. A sentence
 * with no limit word in it is left plain rather than guessed at.
 */
function limitPhrase(sentence: string): string | undefined {
  const lower = sentence.toLowerCase();
  let at = -1;
  for (const word of LIMIT_WORDS) {
    const found = lower.indexOf(word);
    if (found !== -1 && (at === -1 || found < at)) {
      at = found;
    }
  }
  if (at === -1) {
    return undefined;
  }
  // The end of the sentence, without the full stop, because a highlighted
  // full stop reads as a mistake.
  let phrase = sentence.slice(at).replace(/[.\s]+$/, "");
  if (phrase.length > LONGEST_MARK) {
    const comma = phrase.indexOf(",");
    if (comma > 0) {
      phrase = phrase.slice(0, comma);
    }
  }
  return phrase.length > 0 ? phrase : undefined;
}

function readQuote(value: unknown, where: string): Quote {
  const holder = holderAt(value, where);
  // An unexplained quote is the one thing the pages must never show, so this
  // is refused before the shape check below and with its own reason. The
  // export leaves such an idea out, and this is the second place it is
  // caught, because the file can also be written by hand.
  const summary = holder["plain_summary"];
  if (typeof summary !== "string" || summary.trim() === "") {
    throw new Error(
      `${where} has no plain summary. A quote with nothing explaining it ` +
        `must not reach a reader, so nothing is built.`,
    );
  }
  const sentence = text(holder, "sentence", where);
  // A phrase that is not inside the sentence would highlight words nobody
  // published, so it is dropped rather than shown.
  // No run has ever written this field: the pipeline does not pick a phrase
  // yet, so every quote in the real export arrives without one. Until it
  // does, the limit word in the sentence decides, which keeps the highlight
  // a slice of what the authors wrote either way.
  const phrase = holder["gap_phrase"];
  const gap =
    typeof phrase === "string" && phrase.trim() !== "" && sentence.includes(phrase)
      ? phrase
      : limitPhrase(sentence);
  return {
    sentence,
    gap_phrase: gap,
    plain_summary: summary,
    paper_title: text(holder, "paper_title", where),
    paper_url: text(holder, "paper_url", where),
    paper_year: count(holder, "paper_year", where),
  };
}

function readSolution(value: unknown, where: string): Solution {
  const holder = holderAt(value, where);
  return {
    name: text(holder, "name", where),
    url: text(holder, "url", where),
    kind: text(holder, "kind", where),
  };
}

function readProposal(value: unknown, position: number): Proposal {
  const where = `Idea ${position + 1} of the export`;
  const holder = holderAt(value, where);
  const quotes: Quote[] = [];
  for (const quote of list(holder, "quotes", where)) {
    quotes.push(readQuote(quote, `A quote of ${where.toLowerCase()}`));
  }
  const solutions: Solution[] = [];
  for (const solution of list(holder, "solutions", where)) {
    solutions.push(readSolution(solution, `A solution of ${where.toLowerCase()}`));
  }
  return {
    id: text(holder, "id", where),
    published_at: text(holder, "published_at", where),
    title: text(holder, "title", where),
    problem: text(holder, "problem", where),
    how_it_differs: text(holder, "how_it_differs", where),
    getting_started: text(holder, "getting_started", where),
    problem_domain: text(holder, "problem_domain", where),
    research_domain: text(holder, "research_domain", where),
    arxiv_category: maybeText(holder, "arxiv_category"),
    arxiv_category_name: maybeText(holder, "arxiv_category_name"),
    quotes,
    solutions,
  };
}

let alreadyRead: Site | null = null;

/**
 * The whole site, read once per build.
 *
 * Every page asks for this, and a build writes many pages, so the file is
 * read and checked once and held.
 */
export function site(): Site {
  if (alreadyRead !== null) {
    return alreadyRead;
  }
  if (!fs.existsSync(SITE_JSON)) {
    throw new Error(MISSING_FILE);
  }
  const holder = holderAt(JSON.parse(fs.readFileSync(SITE_JSON, "utf8")), "The export");
  const proposals: Proposal[] = [];
  const raw = list(holder, "proposals", "The export");
  for (let position = 0; position < raw.length; position += 1) {
    proposals.push(readProposal(raw[position], position));
  }
  const domains: string[] = [];
  for (const domain of list(holder, "domains", "The export")) {
    if (typeof domain !== "string" || domain.trim() === "") {
      throw new Error("The export holds a field with no name.");
    }
    domains.push(domain);
  }
  alreadyRead = { proposals, domains };
  return alreadyRead;
}

/**
 * Turn a field name into a file name, so "food security" has no space in it.
 *
 * The same rule as `_file_name` in src/fynd/stubs.py. Anything that is not a
 * letter, a digit or a dash becomes a dash, so a name holding a slash cannot
 * send a page outside the built folder.
 */
export function fileNameFor(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

/**
 * The fields that hold at least one published idea, in the export's order.
 *
 * A field with none is left out rather than linked to an empty page, which is
 * the failure the ticket names.
 */
export function fieldsWithIdeas(): { name: string; slug: string; count: number }[] {
  const all = site();
  const found = [];
  const slugsSeen = new Map<string, string>();
  for (const domain of all.domains) {
    const slug = fileNameFor(domain);
    // Two field names can turn into one file name, for example "food
    // security" and "food-security". Both are allowed in the database,
    // because the name is the primary key. One page would then stand for
    // both and the second field's ideas would be unreachable.
    const taken = slugsSeen.get(slug);
    if (taken !== undefined) {
      throw new Error(
        `The fields "${taken}" and "${domain}" both become the page ` +
          `${slug}, so one of them would have no page. Rename one of them.`,
      );
    }
    slugsSeen.set(slug, domain);
    const inDomain = ideasIn(domain);
    if (inDomain.length > 0) {
      found.push({ name: domain, slug, count: inDomain.length });
    }
  }
  return found;
}

/** The published ideas in one field, newest first. */
/**
 * The first quoted sentence inside a field, or nothing.
 *
 * The band on the home page and the list of every field both stand one
 * sentence next to a field's name, and they have to be the same sentence,
 * so the choice is made once here. (1 January)
 */
export function firstQuoteIn(domain: string): Quote | undefined {
  for (const idea of ideasIn(domain)) {
    const quote = idea.quotes[0];
    if (quote !== undefined) {
      return quote;
    }
  }
  return undefined;
}

export function ideasIn(domain: string): Proposal[] {
  const found = [];
  for (const proposal of site().proposals) {
    if (proposal.problem_domain === domain) {
      found.push(proposal);
    }
  }
  // An ISO 8601 date sorts the same way as the date it names, so the strings
  // are compared as they are.
  found.sort((first, second) => second.published_at.localeCompare(first.published_at));
  return found;
}

/** The field whose file name is this one, or undefined for an unknown one. */
export function fieldNamed(slug: string): string | undefined {
  for (const domain of site().domains) {
    if (fileNameFor(domain) === slug) {
      return domain;
    }
  }
  return undefined;
}

/** The one idea with this id, or undefined. */
export function ideaWithId(id: string): Proposal | undefined {
  for (const proposal of site().proposals) {
    if (proposal.id === id) {
      return proposal;
    }
  }
  return undefined;
}

/**
 * Every published idea, newest first.
 *
 * The home page shows the feed before it shows the fields, so it asks for
 * the whole list rather than walking the fields and joining them up.
 */
export function allIdeas(): Proposal[] {
  const found = [...site().proposals];
  // An ISO 8601 date sorts the same way as the date it names.
  found.sort((first, second) => second.published_at.localeCompare(first.published_at));
  return found;
}
