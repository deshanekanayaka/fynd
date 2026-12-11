# External references

## Kinde system design video and board

- Video repo: https://github.com/ski043/kinde-systems-design
- Shared Excalidraw board (reference diagram, not editable by us): https://app.excalidraw.com/l/5ZAEJMPvulF/1vJuPhWa3zo
- Saved screenshots: [docs/reference/kinde-system-design/](reference/kinde-system-design/)
  - `marshaldesk-overview.png`, the worked example's full system overview. MarshalDesk is a fictitious AI support tool.
  - `middleware-ladder.png`, the four-step request check: session, organization, permission, entitlement.
  - `contract-first-api.png`, the API-contract-first teaching frame.

What Fynd takes from it: the drawing style, with one frame per concept, a short label under each box, and a legend. Fynd also takes the idea of a "middleware ladder," a numbered, in-order list of checks that every request passes through.

Fynd's own diagram will skip the parts of MarshalDesk that do not apply. These are Kinde (auth-as-a-service), Stripe billing, and the realtime chat layer, since Fynd has none of those.

License: not checked yet. Check the repository's license file before you reuse any of its code or diagram source. The style alone is not enough to check.

## PaperQA2 (Future House)

- Repo: https://github.com/Future-House/paper-qa
- License: Apache 2.0. Reuse of code is allowed with attribution. Read the LICENSE file before you copy any file.

What it does: it answers a question from a set of scientific papers, and every sentence of the
answer carries a citation. It runs three phases. Phase one searches for papers and embeds them.
Phase two ranks the chunks of each paper and writes a scored summary of each chunk. Phase three
writes the answer from those summaries.

What Fynd can take: the shape of pipeline steps 2, 3 and 7. PaperQA2 calls Semantic Scholar,
Crossref and Unpaywall for metadata and open access status, which is the same set Fynd needs. Its
chunk-then-score-then-cite order is the pattern behind "pull out gap sentences and keep the exact
quote". Its relevance score cutoff is the pattern behind rejecting a weak quote before a paid call.

How it finds and reads papers, read on 5 December 2026 in the repository itself. Four metadata
clients sit in `src/paperqa/clients/`, which are `crossref.py`, `openalex.py`,
`semantic_scholar.py` and `unpaywall.py`. The Unpaywall client reads `best_oa_location` and takes
`url_for_pdf` from it, with an email parameter and a ten second timeout, so a free copy of a
paywalled paper is found by the same route Fynd chose on 5 December. The text itself comes from PDF
readers in separate packages, which are pymupdf, pypdf, docling and nemotron. The main path is
still a folder of PDFs the user supplies, and the README says the project holds licences for
papers it cannot share, so even this reference has no automated way past a paywall.

What Fynd does not take: the whole retrieval-augmented generation engine. Fynd does not answer
free-text questions, so it needs no vector store and no embedding step in version 1. Clustering
(FR25) is the only place embeddings come back.

## ScholarScout

- Repo: https://github.com/neej4/ScholarScout
- License: MIT. Reuse of code is allowed with attribution. Read the LICENSE file before you copy any file.

What it does: the user states a goal, and the tool returns project ideas backed by papers. It runs
five phases: fetch papers from several sources, detect trends and cluster, generate ideas with a
model, score and filter the ideas, then write a deep dive for the top ones.

What Fynd can take: this is the closest match in shape to the Fynd pipeline, closer than the two
references above. Three parts are worth reading in detail. Its novelty check compares a new idea
against the ideas it already holds, by semantic similarity with a Jaccard fallback, and that is the
cross-run duplicate problem in the decisions file. Its quality score runs on a 1 to 10 scale and
drops the low scores, which is the same job as Fynd's judge. Its evidence grounding ties each claim
back to a fetched paper by number, which is the same job as Fynd's quote check.

How it finds and reads papers, read on 5 December 2026 in the repository itself. Eight fetchers sit
in `src/core/fetchers/`, which are arXiv, OpenAlex, Semantic Scholar, PubMed, Crossref, DOAJ,
Scopus and DBLP. Every one of them returns a title and an abstract and stops there. The arXiv
fetcher cuts the abstract at 150 words, the PubMed fetcher asks efetch for `rettype=abstract`, and
the OpenAlex fetcher rebuilds the abstract from the inverted index. There is no full text fetch, no
PDF parser and no open access lookup anywhere in the project.

That is the finding that matters for Fynd. The closest project in shape builds its ideas from
abstracts alone, which is why its ideas cannot carry a quote that a reader finds word for word in
the paper. Fynd's low fetch rate is the price of the thing that makes it different.

What Fynd does not take: the eight paper sources, the per-request goal input, and the model
provider list. Fynd publishes a fixed catalog, so the ideas live in a database and not in one
response.

The open question these two raise: Fynd is still the only catalog-shaped project on this list. Both
of these return a result to one person on demand. Neither one keeps a browsable, reviewed set of
proposals, so neither answers the review queue question or the published-page question.

## The supervisor's final-year project guide

- Saved at [docs/reference/project-marking-guide.md](reference/project-marking-guide.md)
- Source: notes the owner received from his supervisor, pasted into the design session on
  28 November 2026. No public link. Not licensed for redistribution, so treat it as private
  course material and do not publish it on the site.

What Fynd takes from it: the facts a marker rewards. A named problem domain, a named research
domain, a validated gap, and a difficulty the student can meet. These are the facts a Fynd
proposal must carry, and the first two are the filters on a category page.

## The Candoor backend design board

- Video: https://www.youtube.com/watch?v=1vxfow0M-k0
- Board shown in it: a private Excalidraw file called "Candoor Backend Design". Fynd has no copy, only screenshots taken from the video.

A walk through a board that designs a chat feature before any code is written. What Fynd takes from
it: the method and not the content. One numbered frame per question, every option given a verdict
and a list of what it buys and costs, the obvious objection answered with arithmetic, and the
rejected option drawn rather than described. The write-up is
[docs/system-design/how-to-design-a-ticket.md](./system-design/how-to-design-a-ticket.md).

License: none needed. Nothing was copied. The content of that board is a chat feature for another
product, and Fynd reuses none of it.

## LangGraph Research Assistant Agent

- Repo: https://github.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent
- Read notes: [docs/research/langgraph-research-assistant-agent.md](research/langgraph-research-assistant-agent.md)
- License: none, all rights reserved. The README holds a "License: MIT" sentence, but the
  repository has no LICENSE file and the GitHub API reports no license, so no license was granted.
  Do not copy any of its code. The author also explains the project end to end in a video, and an
  explanation grants no license either. Read it to understand the logic, then write Fynd's own
  code.

What it does: it is a port of the LangChain analyst-interview demo. It invents analyst personas,
interviews a fictional expert played by the same model, grounds the answers in Tavily web search,
and glues the transcripts into a Markdown report. Three graphs are registered in `langgraph.json`.

What Fynd can take: three prompt patterns, and nothing else. The wrapper model that holds a list,
which is the shape for structured output on `find_gap_sentences`. The grounding clause that tells
the model to use only the given context and not to paraphrase. The document wrapper that carries
the source link next to each piece of context, so a cited sentence keeps its paper.

What Fynd does not take: LangGraph itself. Fynd's `discover` is nine steps in a straight line with
no branching. It already resumes through `papers.outcome` and `papers.retry_after`. A graph engine
and a checkpointer would add a second copy of facts the database already holds. Fynd also
does not take the analyst personas, because a fabricated expert is the opposite of a quote from a
real paper. Tavily does not fit `PaperSearch`, because it returns no source id, year or author list
and takes no year filter.

What it is missing, and what that teaches: it has no paper search, no retries, no timeouts, no cost
tracking and no persistence in its own code. Those four are the parts Fynd needs most, so this
reference teaches prompt shape and not pipeline shape.


## The products this one is measured against

Named by the owner on 5 December 2026 as the products he uses daily and is satisfied with. Nothing
is copied from any of them. They are here because the decision of 5 December on the home page was
argued from what they have in common. See
[decisions.md](./system-design/decisions.md).

| Product | Link | What Fynd takes from it |
|---|---|---|
| Claude | https://claude.ai | A single box takes any words, and the answer is useful before the user learns any feature. |
| ChatGPT | https://chatgpt.com | The same shape, and the proof that free text beats a menu for a user who cannot name what they want. |
| Grammarly | https://www.grammarly.com | The work appears where the user already is, with no screen to visit first. |
| YouTube | https://www.youtube.com | One job, done well, with a feed that shows something good before the user acts. |
| Instagram reels | https://www.instagram.com | A ranked feed that keeps improving. Fynd cannot copy this, because it stores no behavior about a visitor, and that limit is recorded in the 5 December decision. |
| Handy | https://github.com/cjpais/handy | One key press, free, and accurate. The lesson is that a product earns trust through output quality, not through features. |
| Sleep Calculator | https://sleepcalculator.com | Two ways in, one typed and one that needs no typing, and an answer on the first screen. This is the shape of the run panel: paste a key, or press the replay. |

Licenses: Handy is a public repository, so read its LICENSE file before you copy any code. Nothing
is copied from the six hosted products, and their names appear only as design references.


## The 2026 hiring write-ups behind the launch queries

Read on 6 December 2026, to check the claim that the launch queries aim at work employers hire for.
Nothing is copied. These are market write-ups and not research, so treat them as weak evidence that
agrees with itself rather than as a measurement.

- https://www.metaintro.com/blog/software-engineer-job-listings-spike-2026-ai-demand
- https://jobsbyculture.com/blog/top-ai-ml-skills-employers-hire-for-2026
- https://interviewkickstart.com/skills/mlops-engineer

What they agree on: artificial intelligence engineer is the fastest growing job title in the United
States on LinkedIn's list, and the named skills are retrieval-augmented generation, agents,
evaluation, fine tuning, and model deployment with Docker, Kubernetes and monitoring. That set is
the research angle of the nine seed queries in
[decisions.md](./system-design/decisions.md).


## System design boards for interview practice

- Repo: https://github.com/swaymun/system-design-excalidraws
- Fifteen Excalidraw boards for well known systems, for example TinyURL, Netflix, WhatsApp and
  Ticketmaster. Read on 6 December 2026.
- License: none stated in the repository. Nothing is copied.

What Fynd takes: the habit of numbering the path through a diagram so a reader follows one request
from the first box to the last, and the habit of keeping the requirements and the arithmetic on the
board beside the drawing. Section 1 now carries yellow numbers 1 to 8 for that reason.

What Fynd does not take: the long paragraphs of notes written straight onto the board. Fynd keeps
reasoning in decisions.md and leaves boxes and labels on the board.


## Retrieval basics: BM25, vector search, hybrid search and the metrics

- Cleaned-up transcript of an AI system design video, framed as debugging a failing
  retrieval-augmented chatbot. Read on 11 December 2026.
- License: none. Nothing is copied, and no number from it is Fynd's own.

What it teaches, and why it is here. It walks one incident: a support chatbot that answered a
question about a product code with instructions for a password reset, because the team had
replaced keyword search with vector search alone. The useful part is the method, not the fix. It
measures retrieval on its own, hands the model the right chunks by hand to prove the model was
never the problem, and only then changes the retriever.

What Fynd takes. Four things, all of them now in the tickets. The three parts of BM25 by their
intuition, which are inverse document frequency, term frequency saturation and length
normalisation, and which are in the concepts of #32 because BM25 is the baseline that ticket
measures. Reciprocal rank fusion with the reason for its constant, in #33. The difference between
recall@k and hit rate@k, which retrieval write-ups use interchangeably and which #32 now states
separately. And oracle retrieval as an experiment, in #29.

The numbers in it belong to its own system and not to Fynd: recall at five of 71 per cent, 96 per
cent answers with the right chunks handed over, and 89 per cent after the fix. They are quoted in
the tickets as a worked case, and they are labelled as such.

The chunking lesson is the one to keep. A refund policy was cut so that one chunk held "refunds for
goods" and the next held "damaged", and no chunk held both, so semantic search could not find it
either. Heading-aware chunking fixed it, with the rule that every continuation chunk repeats the
heading. Fynd's fetch already keeps headings, which is why #29 can take that route.


## Natural language inference, or textual entailment

- Cleaned-up transcript of a university natural language processing lecture, by Jordan
  Boyd-Graber at the University of Maryland, crediting Adam Poliak's survey. Read on 11
  December 2026.
- License: none. Nothing is copied.

What it teaches. Given a premise and a claim, decide whether the premise supports it, rules it out,
or settles nothing. The task is older than the current models and it has a careful definition: the
PASCAL challenge that set it up asks for entailment as a person would read it, and allows a
conclusion that is almost certain, because strict logic settles almost nothing. The lecture also
lists the skills a contradiction needs, which are opposites in word meaning, where a negation
attaches, argument structure, verbs that say whether a thing happened, numbers, and world
knowledge.

What Fynd takes. The vocabulary and one check. The vocabulary is in #9, because deciding that two
gap sentences name the same missing thing is entailment both ways, and in #11 and #12, because
checking that a summary says only what its quote says is the same task with the quote as the
premise. The check is the partial-input baseline: on the standard dataset, a model shown only the
claim and never the premise scores about two thirds against one third for guessing, because the
people who wrote the data left patterns in the words. #9, #11, #12 and #16 each now name the
version of that test which applies to them, and #16's is the important one, because an exam a
shortcut can win is not measuring what it claims.

The datasets named, for reading: SNLI and MultiNLI for entailment, and PAWS for paraphrase, which
exists because word overlap fools everything.


## AI's sentence embeddings, demystified

- Article: https://medium.com/data-science/ais-sentence-embeddings-demystified-7c9cce145dd2
- Read on 11 December 2026 through a mirror.
- License: none. Nothing is copied.

What it teaches. The history of turning a sentence into numbers, from n-gram counts and TF-IDF in
the 1970s, through word vectors and averaging them, to transformers and BERT, and then to the
sentence models used today, which pass a sentence through a token model and pool the word vectors
into one.

What Fynd takes. One fact, and it changed the concepts in #9. The sentence embedding models people
reach for were fine-tuned on natural language inference and sentence similarity data. So the cheap
first stage of #9, which compares vectors, and its expensive second stage, which asks about
entailment, are the same task at two prices. That is worth knowing before choosing either.

What it does not cover, so do not look for it there: cosine similarity itself, contrastive or
triplet training, anisotropy and whitening, and the negation weakness. The negation weakness is in
the retrieval transcript above and in the concepts of #9.
