/**
 * The seven steps of one discovery run, in the order they happen.
 *
 * The counts come from one recorded run. Both the home page and the how it
 * works page read them from here, so the two can never drift apart.
 */

export type Step = {
  what: string;
  detail: string;
  result: string;
  paid: boolean;
};

export const STEPS: Step[] = [
  {
    what: "Search open-access papers",
    detail: "arXiv, the last five years, full text available",
    result: "37 found",
    paid: false,
  },
  {
    what: "Read the whole paper",
    detail: "four routes, the cheapest one first",
    result: "29 read",
    paid: false,
  },
  {
    what: "Lift the sentences that name a gap",
    detail: "only sentences the authors wrote",
    result: "41 lifted",
    paid: true,
  },
  {
    what: "Prove each sentence is in the paper",
    detail: "word for word, and the link has to open",
    result: "33 dropped, 8 kept",
    paid: false,
  },
  {
    what: "Compare it with what already exists",
    detail: "apps, repositories and newer papers",
    result: "6 still different",
    paid: true,
  },
  {
    what: "Write the blueprint",
    detail: "the problem, the difference, and where to start",
    result: "6 written",
    paid: true,
  },
  {
    what: "Mark it out of ten",
    detail: "below the line is dropped, with its reason",
    result: "4 published",
    paid: true,
  },
];
