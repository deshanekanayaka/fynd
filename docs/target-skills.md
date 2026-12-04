# The skills these job adverts ask for

Read this file before you plan work. It is the list of skills the owner wants Fynd to
demonstrate, taken from twelve real job adverts for artificial intelligence engineering roles in
the United Kingdom, collected on 4 December 2026.

This file is not a product requirement. docs/PRD.md says what Fynd does for a student. This file
says what Fynd has to show an employer. When the two disagree, the pull request says which one won
and why.

## How to read the count

The count is the number of the twelve adverts that name the skill. A skill named by ten adverts is
not a preference. It is the entry fee.

## The skills, most asked for first

| Count | Skill | What an advert calls it |
|---|---|---|
| 12 | Production Python | Clean, tested, maintainable code, not a prototype |
| 11 | Retrieval | RAG, embeddings, vector databases, hybrid search, chunking, retrieval evaluation |
| 11 | Agents | Tool calling, multi-step loops, orchestration, LangGraph, memory, a stop rule |
| 10 | Evaluation | Curated test sets, regression tests, LLM as a judge, benchmarking |
| 10 | Cloud | AWS, GCP or Azure, and the services that run a job on one |
| 8 | Delivery engineering | CI and CD, containers, infrastructure as code, Terraform, reproducibility |
| 8 | Observability | Tracing a run, cost per call, latency, token counts, monitoring in production |
| 6 | Tool servers | Model Context Protocol, capability design, versioning, backward compatibility |
| 6 | Guardrails and security | Prompt injection, permission boundaries, deny by default, secret handling |
| 6 | Responsible artificial intelligence | Governance, provenance, privacy, a human in the loop where one belongs |
| 5 | Context and memory | Long and short term memory, context management over a long session |
| 4 | Explaining trade-offs | Writing and speaking about cost, latency and quality to a non-technical reader |
| 3 | Front end | TypeScript, React, Next.js |
| 3 | Knowledge graphs | Ontology, entity resolution, graph retrieval, a semantic layer |

## What Fynd already demonstrates

| Skill | Where it lives today |
|---|---|
| Production Python | The pipeline, the seams in `src/fynd/adapters.py`, the test suite |
| Evaluation | Issue 16, the judge exam against twenty proposals the owner graded |
| Observability | The `model_calls` table, and the measured numbers of 3 December |
| Guardrails and security | The quote check of issue 7, and NFR21 on the visitor key |
| Responsible artificial intelligence | Every proposal carries a line saying a machine produced and checked it |
| Explaining trade-offs | docs/system-design/decisions.md, which names the cost of every choice |
| Front end | Issue 19, the Next.js front end |

## What Fynd records but parks

Every skill below is already written down somewhere. None of them is in version 1. That is the real
problem, because a skill scheduled for after launch is not in the thing an employer opens.

| Skill | Where it is recorded | Where it sits |
|---|---|---|
| Agent loop, tools, stop rule | decisions.md, 1 Dec: LangGraph "only if issue 10 earns it" | An open question on one later issue |
| Model Context Protocol server | docs/PRD.md line 327, the Later list | After launch |
| Cloud and infrastructure as code | docs/PRD.md line 328, "Moving to AWS with Terraform" | After launch |
| Embeddings and vector search | decisions.md: FR25 clustering, pgvector | Issue 18, after launch |
| Retrieval measurement | docs/retrieval-set-grading-rule.md, from fynd-v1 | Nothing in this repository uses it |
| Fine-tuning a gap sentence model | docs/PRD.md section 7, the AI engineering row | After launch |
| Agents and tool calling | docs/PRD.md decision log, "auto-updating via agents and tool calling" | Named as a decision, built by nothing |

The diagrams agree. `system-design.excalidraw` draws nine numbered steps in a straight line, and its
own legend has a dashed border meaning "later, not in version 1". No box on any frame is an agent
loop, a vector store, a tool server or a cloud resource.

The LangChain entry of 1 December is the sharpest example. It puts LangChain in the models adapter
as glue, and it says plainly that neither tool makes the output more accurate. That reasoning is
correct for the product and wrong for the portfolio, because the adverts ask for the loop and not
for the glue.

### What to move forward, and where it fits

Retrieval goes into issue 9 and issue 18, which both already have to know when two papers state the
same gap. Store a vector per gap sentence in the Postgres database that already exists, search it
beside the keyword search, and publish recall and nDCG against a graded set.

The agent loop goes into issue 5 and issue 6, not issue 10. A first search returns papers that fail
the checks, and the loop writes a different query and tries again. Give it three tools: search for
papers, fetch the full text, check a quote. Expose the same three tools as a Model Context Protocol
server, which closes two rows for the price of one.

Cloud and Terraform go into issue 14, the first public deploy, instead of a line in the Later list.
The platform has to have a permanent free allowance and to scale to zero, because the owner pays
nothing after the deploy.

## What this list does not ask for

No advert asks for a chat interface. Six ask for evaluation and tracing of something that already
works. A chat box also makes Fynd look like the research assistant it exists to differ from, so the
interaction a visitor gets is the live progress of their own run, which FR11 already requires.

## The order to build in

1. Retrieval, because the measurement method already exists and the catalog quality depends on it.
2. Agents and the tool server, because they are the largest gap and they change issue 5 and issue 6.
3. Cloud and infrastructure as code, because a scheduled job needs the pipeline to be finished first.

Evaluation, observability and guardrails are already in the plan. Keep them, and make the numbers
public, because a number on a page is the evidence an employer reads.

## What this file already changed

Settled on 4 December 2026 and recorded in docs/system-design/decisions.md. Retrieval ranking,
the agent loop, the Model Context Protocol server and the cloud deploy are in version 1, as FR31,
FR32 and NFR22. LangGraph goes on the paper-finding loop only. The run record of issue 27 is also
sent to Langfuse. The rows above that say "after launch" describe what was true before that session.
