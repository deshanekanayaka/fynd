# Fynd glossary

Plain meanings for the words this project uses in a particular way. Add a word here the first time
a document or a column name needs it. Keep each entry to one or two sentences.

## The content

**Proposal.** One final-year project idea, written up and stored as one row. It holds the problem,
the quote it came from, what already exists, how it differs, and the getting started guide.

**Gap.** A sentence in a research paper where the authors say what is still missing or unsolved.
A gap is the seed of a proposal.

**Quote.** The exact sentence from the paper, copied word for word. Fynd never paraphrases a quote,
because the trust claim depends on a reader finding that sentence in the real paper.

**Plain summary.** The same quote written in day-to-day words, next to it, for a reader who does
not read papers.

**How it differs.** The reason this proposal is worth building when something similar already
exists. It is one of four kinds: a missing feature, a different platform, an outcome people want
and do not get, or a better approach.

**Problem domain.** The field the problem lives in, for example healthcare, finance, or transport.
One value per proposal, from a fixed list.

**Research domain.** The discipline the paper belongs to, for example machine learning, natural
language processing, or software engineering. Nobody types it. The pipeline copies the paper's own
arXiv category, such as `cs.CL`, and a table in `src/fynd/domains.py` turns that code into a name a
student reads. One value per proposal, from a fixed list.

**Label.** A paper's own arXiv category and arXiv's own words for it, for example `cs.CL` and
Computation and Language. It is stored as the paper found it and never reworded.

**Shelf.** The familiar name a student browses by, for example machine learning. A code sits on a
shelf on purpose, and the reason sits in the table beside it. One name used to do both jobs, which
is how a paper filed under Applications came to be printed as time series and forecasting. Issue 50
split them on 25 December: `src/fynd/domains.py` now holds one row per code, carrying arXiv's own
name, the shelf and the reason, and the idea page prints the shelf with the label under it.

**Domain page.** The page that lists the proposals in one problem domain. It replaced the old
category page, because a category and a problem domain were the same idea twice.

## The work

**Discovery run.** One execution of the whole pipeline for one problem domain, from searching for papers
to writing proposals and routing them. The owner starts it, and later a schedule does.

**The free checks.** The four checks that cost nothing and run before any model call: the paper
date, the quote text, the paper title, and the link.

**The judge.** The model that scores a written proposal against the quality rules. Its agreement
with the owner is the number that decides when publishing becomes automatic.

**Review queue.** Proposals that passed the checks but are not published yet, waiting for the owner
to approve, edit or reject them. In version 1 no person works it, because the judge score decides instead.

**Shown to its requester.** A proposal that the visitor whose key paid for it can read, on the page
where they watched the run. It appears the moment it passes the checks, and nobody else can see it
yet.

**Published.** A proposal that every student can see, in the catalog. A proposal becomes published
when its judge score reaches the cut line. Publishing writes the database first, then rebuilds the
whole site from it and pushes the files to the host.

**Own key.** The model key a visitor pastes in to pay for their own run. Every paid call in that run
is charged to them and not to the project.

**Free sample.** The proposals the owner paid for before launch, which a visitor reads with no key.

**Seed query.** One line of search words for a problem domain, stored in `domain_queries`. A query
pairs the problem domain with a research angle, and it switches itself off when it never produces
a usable quote.

**Route.** One way of reaching the words of a paper, for example arXiv's HTML rendering. A paper
that was read stores the winning route in `papers.full_text_source`, so the share each route reads
is one query.

**Unreadable.** A paper outcome. No route produced the words of this paper, and the paper itself
is the reason. It carries `retry_after` ninety days ahead, because a paper that is closed today
can open later.

**Unreachable.** A fetch that failed for a reason that is not about the paper, such as a timeout
or a refusal. The paper keeps the outcome `pending`, so the next run starts it again.

**Quoted.** A paper outcome. This paper gave at least one sentence that passed all four free
checks, and no proposal cites it yet. It is not settled, so a run that stopped before writing the
proposal leaves the sentences for the next run to use.

**Used.** A paper outcome. A proposal cites a sentence from this paper, so no later run reads it
again.

**Chunk.** One piece of a paper's full text, usually one section, stored with its embedding. The
writer reads the chunks nearest a gap sentence.

**Embedding model.** The model that turns a piece of text into a list of numbers. Fynd records
which model made every vector, because two models produce numbers that cannot be compared.

**Retriever.** The step that fetches the chunks nearest a piece of text. Fynd ranks papers with it,
and hands the best chunks to the writer.

**Catalog server.** A read-only Model Context Protocol server over the published proposals, so a
student inside an AI assistant can search the catalog. It calls no model and writes nothing.

**Visitor label.** One answer a visitor gave while a run executed, saying whether a sentence from a
paper states a gap or not. The labels measure the judge and build the set a tuned model would need.

**The search loop.** The search step choosing its next query from what the last one returned. A
query whose quotes all failed the four checks is rewritten rather than accepted.

**Graded paper set.** A fixed set of papers that the owner marked relevant or not for one query.
Recall and nDCG are measured against it, so a change to the search can be shown to help.

**Recall and nDCG.** Recall is the share of the relevant papers the search found. nDCG scores the
order, so a ranking that puts the better papers first scores higher.

**The cut line.** The judge score a proposal must reach to publish. Below it, the proposal is
rejected with a reason.

**Replay.** One recorded discovery run, played back step by step on a page, so a visitor with no key
sees the work happen. It shows the steps that failed as well as the ones that passed.

## The system

**Read path.** The parts a student request actually touches. In Fynd it is the static host and the
stored pages, and nothing else, which is why a broken pipeline costs no visitor anything.

**Static page.** An HTML file built ahead of time and served as a file. It needs no server and no
database at the moment a student reads it.

**JSONB.** A Postgres column type that holds JSON and can be searched and indexed. Fynd uses it
where the shape is still changing.

## The code

**Seam.** The line where Fynd's own code stops and an outside service starts. Fynd has five, and each
one can be swapped for a fake without the rest of the code noticing.

**Stub.** The fake that stands behind a seam during a test or a trial run. It returns the same made
up answer every time and never uses the network.

**Walking skeleton.** A thin version of the whole path, end to end, with every outside service
stubbed. It proves the shape before any real service is wired in.

**Savepoint.** A small undo point inside a database transaction. A failure rolls back to it instead
of killing the whole transaction, which is what lets a failed run still record why it stopped.
