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

**Research domain.** The discipline the project contributes to, for example machine learning,
cyber security, or software engineering. One value per proposal, from a fixed list. A marker
scores the contribution to each domain separately.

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
