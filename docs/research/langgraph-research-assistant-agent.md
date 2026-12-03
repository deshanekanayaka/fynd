# LangGraph Research Assistant Agent

A read of [Mohamad-Hachem/LangGraph_Research_Assistant_Agent](https://github.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent),
done against the repository's own files and the official LangGraph and LangChain
documentation. No blog posts were used.

The default branch is `main`
([repository metadata](https://api.github.com/repos/Mohamad-Hachem/LangGraph_Research_Assistant_Agent)).
Every file path below is read from
`https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/<path>`.

## Licence: read this first

There is no licence file. The repository tree holds six top-level blobs and no
`LICENSE`, `LICENSE.md`, `LICENSE.txt` or `COPYING`
([tree listing](https://api.github.com/repos/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/git/trees/main?recursive=1);
each of those four names returns HTTP 404 from the raw host). The GitHub API
reports the repository's `license` field as `null`
([repository metadata](https://api.github.com/repos/Mohamad-Hachem/LangGraph_Research_Assistant_Agent)).

The README has a "License" section that says "MIT. Use it, extend it, and build
on it."
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).
A sentence in a README is not a licence file, and no `LICENSE` exists to name a
copyright holder or a year. Treat this repository as all rights reserved. Read
it to learn from it. Do not copy code out of it into Fynd.

The same README also still carries unresolved git conflict markers at the
bottom. The lines `=======` and
`>>>>>>> 374985914f0c6354ffc0a77d282f9297b3518c22` sit directly after the
licence sentence, followed by the old one-line README text
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).
That is a sign of how finished the repository is.

## What the project is

It is a port of the analyst interview pattern: the model invents a panel of
analyst personas, a human approves them, each analyst interviews an "expert"
that is the same model grounded in web search results, and the interview
transcripts are written up into one Markdown report
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).

It is a general topic researcher. It is not a paper search tool. Nothing in it
touches an academic source.

Three graphs are registered for the LangGraph CLI
([langgraph.json](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/langgraph.json)):

| Registered name | Module | Object |
|---|---|---|
| `create_analysts` | `src/agent.py` | `graph` |
| `asnwer_question` (spelled as shown) | `src/answering_questions.py` | `question_answer_graph` |
| `deep_agent` | `src/deep_agent.py` | `graph` |

`main.py` prints "Hello from langgraph-assistant!" and does nothing else
([main.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/main.py)).
There is no command line runner and no test file anywhere in the tree
([tree listing](https://api.github.com/repos/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/git/trees/main?recursive=1)).

## The graphs

### Graph 1: `create_analysts`

Built on `GenerateAnalystsState`
([src/agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/agent.py)).

Nodes: `create_analysts`, `human_feedback`, `dummy`.

Edges:

- `START` to `create_analysts`
- `create_analysts` to `human_feedback`
- `human_feedback` to a conditional edge on `should_continue`, which may return
  `create_analysts` or `dummy`
- `dummy` to `END`

It is compiled with `interrupt_before=['human_feedback']`
([src/agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/agent.py)).

`should_continue` reads `human_analyst_feedback`. If the text is exactly
`"perfect"` it routes to `dummy`. Any other text routes back to
`create_analysts`. Empty or missing feedback routes to `dummy`
([src/utils/edges.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/edges.py)).

There is a bug here. The `human_feedback` node normalizes approval words to
`None` before `should_continue` runs. It returns `None` for `""`, and for
`perfect`, `continue`, `approved` or `yes` after lowercasing
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
So the `human_analyst_feedback == "perfect"` branch in `should_continue` can
never be reached. The behavior is still correct by accident, because `None`
falls through to the same `dummy` target, but one of the two checks is dead
code.

`dummy` is an empty function that returns nothing. Its docstring says "No-op
node that should be interrupted on"
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
No interrupt is configured on it in `src/agent.py`, so it is a pure pass-through
to `END`.

`human_feedback_update` is defined in the nodes file and is wired into no graph.
Its body reads `GenerateAnalystsState["human_analyst_feedback"]`, which
subscripts the class and not an instance, so it would raise if it were ever
called
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).

### Graph 2: `asnwer_question`, the interview subgraph

Built on `InterviewState`
([src/answering_questions.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/answering_questions.py)).

Nodes: `ask_question`, `search_web`, `search_web2`, `answer_question`,
`save_interview`, `write_section`.

Edges:

- `START` to `ask_question`
- `ask_question` to `search_web`, and `ask_question` to `search_web2`, which is
  a fan-out of two
- `search_web` to `answer_question`, and `search_web2` to `answer_question`,
  which is a fan-in
- `answer_question` to a conditional edge on `route_messages`, which may return
  `ask_question` or `save_interview`
- `save_interview` to `write_section`
- `write_section` to `END`

`route_messages` ends the loop when the count of `AIMessage` objects named
`expert` reaches `max_num_turns`, which defaults to 2. Otherwise it reads
`messages[-2]` and ends if that message contains the string "Thank you so much
for your help"
([src/utils/edges.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/edges.py)).

The string match is fragile. The question prompt tells the model to finish with
"Thank you so much for your help!" with an exclamation mark
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)),
and the router looks for the sentence without it. The turn count is the only
reliable stop.

`search_web` and `search_web2` are byte-for-byte the same function with
different names
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
They each ask the model for a search query from the same messages, with
`temperature=0`, so they usually produce the same query and search for the same
thing twice. The README lists "Deduplicate the two Tavily search node
implementations" under Future Improvements
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).

### Graph 3: `deep_agent`, the full report graph

Built on `ResearchGraphState`
([src/deep_agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/deep_agent.py)).

Nodes: `create_analysts`, `human_feedback`, `conduct_interview` (which is
`interview_builder.compile()`, the graph 2 builder compiled a second time),
`write_report`, `write_introduction`, `write_conclusion`, `finalize_report`.

Edges:

- `START` to `create_analysts`
- `create_analysts` to `human_feedback`
- `human_feedback` to a conditional edge on `initiate_all_interviews`, declared
  with the targets `["create_analysts", "conduct_interview"]`
- `conduct_interview` to `write_report`, to `write_introduction`, and to
  `write_conclusion`, a fan-out of three
- A list fan-in edge from `["write_conclusion", "write_report",
  "write_introduction"]` to `finalize_report`
- `finalize_report` to `END`

It is compiled with no arguments: `graph = builder.compile()`. There is no
`interrupt_before` on this graph, unlike graph 1
([src/deep_agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/deep_agent.py)).

`initiate_all_interviews` is the map step. If feedback is present it returns the
string `"create_analysts"`. Otherwise it returns a list of `Send` objects, one
per analyst, each carrying that analyst and a seeded opening `HumanMessage` of
the form "So you said you were writing an article on {topic}?"
([src/utils/edges.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/edges.py)).
This matches the documented pattern: "Return one or more Send objects from a
conditional edge. Each Send names a target node and passes a custom argument as
that invocation's input. LangGraph runs those invocations in parallel"
([LangGraph graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)).

The subgraph is added as a compiled graph object with no wrapper. The docs allow
that when the two states share keys: "When the parent graph and subgraph share
state keys, you can pass a compiled subgraph directly to `add_node` ... No
wrapper function is needed, the subgraph reads from and writes to the parent's
state channels automatically"
([LangGraph subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)).
Here the shared key is `sections`, which both states declare.

`finalize_report` glues the pieces together with string surgery. It strips a
leading `"## Insights"` with `str.strip`, splits on `"\n## Sources\n"` inside a
bare `try`/`except`, and joins introduction, body and conclusion with `---`
separators
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
`str.strip("## Insights")` strips a character set and not a prefix, so it also
eats any leading `I`, `n`, `s`, `g`, `h`, `t`, `#` or space that follows. That
is a real bug.

## The state shape

All three state objects live in one file
([src/utils/states.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/states.py)).
They are `TypedDict`s, not Pydantic models. Pydantic is used only for the
structured output schemas
([src/utils/objects.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/objects.py)).

### `GenerateAnalystsState`

| Field | Type | Written by |
|---|---|---|
| `topic` | `str` | the caller |
| `max_analysts` | `int` | the caller |
| `human_analyst_feedback` | `NotRequired[Optional[str]]` | `human_feedback` |
| `analysts` | `NotRequired[List[Analyst]]` | `create_analysts` |

### `InterviewState`

Subclasses `MessagesState`, so it inherits the `messages` key and its built-in
append reducer.

| Field | Type | Written by |
|---|---|---|
| `messages` | inherited from `MessagesState` | `generate_question` (the analyst turn), `generate_answer` (the expert turn), and the seeded `HumanMessage` inside each `Send` |
| `max_num_turns` | `int` | the caller, read by `route_messages` with a default of 2 |
| `context` | `Annotated[list, operator.add]` | `search_web` and `search_web2`, each returning a one-item list |
| `analyst` | `Analyst` | the parent graph, through `Send` |
| `interview` | `str` | `save_interview` |
| `sections` | `list` | `write_section` |

The `operator.add` reducer on `context` is what lets the two parallel search
nodes both write without one overwriting the other. That matches the documented
reducer behavior, where a key annotated `Annotated[list[str], operator.add]`
"appends with `operator.add`"
([LangGraph graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)).

Note that `sections` inside `InterviewState` is a plain `list` with no reducer,
while `sections` inside `ResearchGraphState` is `Annotated[list, operator.add]`.
The subgraph writes a one-item list and the parent accumulates across every
parallel interview.

### `ResearchGraphState`

| Field | Type | Written by |
|---|---|---|
| `topic` | `str` | the caller |
| `max_analysts` | `int` | the caller |
| `human_analyst_feedback` | `NotRequired[Optional[str]]` | `human_feedback` |
| `analysts` | `List[Analyst]` | `create_analysts` |
| `sections` | `Annotated[list, operator.add]` | the `conduct_interview` subgraph, once per analyst |
| `introduction` | `str` | `write_introduction` |
| `content` | `str` | `write_report` |
| `conclusion` | `str` | `write_conclusion` |
| `final_report` | `str` | `finalize_report` |

### The Pydantic schemas

`Analyst` holds `affiliation`, `name`, `role` and `description`, each a
required `str` with a `Field` description, plus a `persona` property that
formats the four into one block of text. `Perspectives` wraps
`analysts: List[Analyst]`
([src/utils/objects.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/objects.py)).

`SearchQuery` holds a single `search_query: str` field, declared as
`Field(None, description=...)`
([src/utils/states.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/states.py)).
Passing `None` as the first positional argument sets the default to `None` on a
field typed `str`, which is a type mismatch the code gets away with because the
model always fills it.

Because `Analyst` is a Pydantic model and the state is a `TypedDict`, the
analyst arrives at the subgraph as a plain dictionary after serialization.
Three nodes guard against this with the same four lines,
`if isinstance(analyst, dict): analyst = Analyst.model_validate(analyst)`,
repeated in `generate_question`, `write_section` and `generate_answer`
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).

## How it calls models

One provider, one model, one shared client. The whole file is five lines:

```python
llm = ChatOpenAI(model="gpt-4o", temperature=0)
```

([src/utils/models.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/models.py))

Every node imports that one `llm`. There is no per-node model choice, no cheap
model for the small jobs, and no way to override the model through configuration.
The README lists "Add configurable model selection through environment
variables" as a future improvement
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).

### Prompts

All six prompts are plain Python strings in one module, used with
`str.format`
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)):

| Prompt | Placeholders | Used by |
|---|---|---|
| `analyst_instructions` | `topic`, `human_analyst_feedback`, `max_analysts` | `create_analysts` |
| `question_instructions` | `goals` | `generate_question` |
| `search_instructions` | none | `search_web`, `search_web2` |
| `answer_instructions` | `goals`, `context` | `generate_answer` |
| `section_writer_instructions` | `focus` | `write_section` |
| `report_writer_instructions` | `topic`, `context` | `write_report` |
| `intro_conclusion_instructions` | `topic`, `formatted_str_sections` | `write_introduction`, `write_conclusion` |

No LangChain `PromptTemplate` or `ChatPromptTemplate` is used anywhere. Prompts
are formatted by hand and wrapped in a `SystemMessage`. There is no prompt
versioning and no prompt in a database.

`intro_conclusion_instructions` is defined twice in the same file, with
identical text. The second definition silently wins
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)).

The same prompt writes both the introduction and the conclusion. The only
difference is the trailing `HumanMessage`, either "Write the report
introduction" or "Write the report conclusion"
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).

The answer prompt carries the grounding rules that matter: "Use only the
information provided in the context", "Do not introduce external information or
make assumptions beyond what is explicitly stated in the context", and a
numbered citation convention where source `n` is written `[n]` next to the
statement and listed at the bottom
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)).

The section writer prompt enforces a fixed shape, a `##` title, a `###` Summary,
a `###` Sources list, about 400 words maximum, and an explicit instruction to
merge duplicate source links rather than list the same URL twice
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)).

### Structured output

Two call sites use `llm.with_structured_output`, both with a Pydantic model:
`Perspectives` in `create_analysts`, and `SearchQuery` in the two search nodes
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
LangChain documents this as the model-level approach, where "When the provider
supports native structured output, it enforces the schema and avoids most
parsing failures", and it accepts Pydantic `BaseModel` subclasses and returns a
validated instance
([LangChain structured output](https://docs.langchain.com/oss/python/langchain/structured-output)).

Every other call is a bare `llm.invoke(...)` returning free text.

### Retries, timeouts and cost

There are none. Searching every source file finds no `retry`, no
`retry_policy`, no `max_retries`, no timeout, and no `try`/`except` around any
model call. The only `try` in the repository is the bare one in
`finalize_report` that catches a string split failure
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).

LangGraph offers node-level retries that this project does not use. "A retry
policy automatically re-runs a failed node attempt based on exception type and
backoff settings", passed as `retry_policy=` to `add_node` with `max_attempts`
(default 3), `initial_interval`, `backoff_factor`, `jitter` and `retry_on`
([LangGraph fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)).

There is no token counting, no cost tracking, and no spend cap anywhere in the
repository.

## Paper search and full text retrieval

There is none. This is the biggest gap between this reference and Fynd.

The only external data source is Tavily, a general web search API, through
`langchain_tavily.TavilySearch`
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py);
dependency declared in
[pyproject.toml](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/pyproject.toml)).
The client is a module-level singleton configured with `max_results=3` and
nothing else. No date filter, no domain filter, no search depth setting, and no
raw content flag.

No arXiv, no Semantic Scholar, no Crossref, no Unpaywall, no PubMed, no DOI
handling, and no PDF parsing. Nothing in the tree downloads a document.

Failure handling for search is this:

```python
data = tavily_search.invoke({"query": search_query.search_query})
search_docs = data.get("results", data)
```

([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py))

The `data.get("results", data)` line is the whole defense. If the response shape
changes, the raw response is handed to the formatting loop, which immediately
indexes `doc["url"]` and `doc["content"]` on each item and raises a `KeyError`
or a `TypeError`. An empty result list produces an empty context string and the
answer node is still called and still paid for.

There is no rate limit handling, no backoff, no caching of a query already run,
and no deduplication between the results of `search_web` and `search_web2`, which
usually fetch the same three documents twice.

Documents are formatted into one string per search node:

```python
f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>'
```

joined with `\n\n---\n\n`
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
That XML-ish wrapper is the only structure the citation prompt has to work with.
The URL is in the text, so the model copies it back out by hand. There is no
machine-readable link between a claim and its source.

## Persistence

No checkpointer is passed to any `compile()` call
([src/agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/agent.py),
[src/answering_questions.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/answering_questions.py),
[src/deep_agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/deep_agent.py)).
There is no `InMemorySaver`, no `PostgresSaver`, no `SqliteSaver`, no store, and
no database of any kind. Reports are never written to disk. The README lists
"Persist reports to Markdown files or a lightweight database" as a future
improvement
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).

The project gets away with this only because it is run through
`uv run langgraph dev`
([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)),
and the server supplies persistence for it: "When using the Agent Server, you do
not need to implement or configure checkpointers or stores manually. The server
handles persistence infrastructure behind the scenes"
([LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)).
The CLI is installed with the in-memory extra, `langgraph-cli[inemem,inmem]`,
where the first name is a typo
([pyproject.toml](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/pyproject.toml)).

This matters for the human-in-the-loop step. The docs are explicit: "To use
`interrupt()`, you need: 1. A checkpointer to persist the graph state (use a
durable checkpointer in production)"
([LangGraph human in the loop](https://docs.langchain.com/oss/python/langgraph/add-human-in-the-loop)).
Import this project's graph into a plain Python script, call `invoke`, and the
`interrupt` in `human_feedback` has nothing to persist to.

One more documented behavior bites here. On resume, "the runtime restarts the
entire node from the beginning, it does not resume from the exact line where
`interrupt()` was called. This means any code that ran before the `interrupt()`
will execute again"
([LangGraph human in the loop](https://docs.langchain.com/oss/python/langgraph/add-human-in-the-loop)).
In this project `interrupt` is the first statement in `human_feedback`, so
nothing paid re-runs. That is luck rather than design, and it is the rule Fynd
must respect if it ever puts a model call before an interrupt.

## What Fynd can borrow

Ideas only. The licence section above rules out copying code.

**The judge-before-you-pay ordering is already better in Fynd, and this
reference confirms why.** This project pays for an answer even when the search
returned nothing, because the context string is built unconditionally and the
answer node always runs
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
Fynd's pipeline puts the four free checks at step 4, ahead of every paid step,
for exactly this reason (`src/fynd/pipeline.py`). Nothing to change, but it is a
worked example of the cost of getting it wrong.

**For the `Models` seam: structured output with a Pydantic model as the schema
for extraction.** `create_analysts` asks for a `Perspectives` wrapper object
holding a list, rather than asking for a bare list
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py),
[src/utils/objects.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/objects.py)).
`find_gap_sentences` has the same shape: one call, many results. A single
wrapper model with one list field, with a `Field(description=...)` on each
member field, is the pattern. The `Field` descriptions are the real prompt for
the schema, and they are cheaper than prose in the system message.

**For the `Models` seam: the grounding clause.** The answer prompt's "Use only
the information provided in the context" and "Do not introduce external
information or make assumptions beyond what is explicitly stated in the context"
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py))
is the clause `find_gap_sentences` needs, because Fynd wants the author's own
sentence word for word and not the model's paraphrase of it.

**For the `Models` seam: the "merge duplicate sources" rule.** The section
writer prompt names the failure and shows the wrong and right output side by
side
([src/utils/prompts.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/prompts.py)).
Showing a short wrong example next to the right one is worth copying as a
technique for `write_proposal` and `plain_summary`.

**For the `FullText` seam: the document wrapper.** Wrapping each source in
`<Document href="...">...</Document>` and joining with a separator
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py))
is a cheap way to give the model a clear boundary between sources in one long
prompt. If Fynd ever passes more than one paper's text to a single call, this is
the shape.

**For the `Models` seam: the separate "say it plainly" call.** This project
keeps section writing, report writing, and introduction writing as separate
nodes with separate prompts rather than one giant prompt
([src/deep_agent.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/deep_agent.py)).
Fynd already splits `write_proposal`, `plain_summary` and `judge` the same way.
This is a second vote for that split, because each small call is separately
priced and separately measurable, which is what the `model_calls` table wants.

**One prompt, two jobs, chosen by the final user message.** The introduction and
conclusion share one system prompt and differ only in the trailing
`HumanMessage`
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
If Fynd ever wants two close variants of the same output, this halves the prompt
text to maintain.

**A loop with two independent stop conditions.** `route_messages` stops on a
turn count and on a sentinel phrase
([src/utils/edges.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/edges.py)).
Keep the count as the hard ceiling. The lesson from the broken phrase match is
that the ceiling has to be the one you trust, and the phrase is only an early
exit.

## What would not fit Fynd

**LangGraph itself, for the discovery pipeline.** Fynd's `discover` is a
straight-line sequence of nine steps with no branching, no loop and no fan-out
(`src/fynd/pipeline.py`). The payoff of a graph is conditional routing,
parallel fan-out and resumable state. Fynd has none of those needs in the
discovery path, and it already has its own resume mechanism in the `papers`
table's `outcome` and `retry_after` columns. A graph framework here would add a
dependency and a second source of truth about what has run.

**The checkpointer, as a persistence story.** LangGraph's checkpointer stores
graph state, keyed by thread. Fynd's durable record is a set of normalized
Postgres tables (`papers`, `quotes`, `proposals`, `model_calls`) that the site
reads from directly. A checkpointer would be a second, opaque copy of the same
facts. Fynd's existing design, where each step writes its own row inside its own
savepoint, is the better fit.

**The analyst persona panel.** Inventing fictional experts and interviewing them
generates text that reads like research but has no source behind the expert's
opinions. Fynd's whole premise is the opposite: a quote must be an author's own
sentence from a real paper, carried through to a `CitedQuote` with the paper's
title, URL and year (`src/fynd/adapters.py`). Do not borrow this pattern.

**Tavily, for paper search.** It is a general web search API returning
`url` and `content` strings
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
Fynd's `PaperSearch.search` has to return a `Paper` with `source_id`, `title`,
`authors`, `year` and `url`, and the `since_year` filter is a hard requirement
(`src/fynd/adapters.py`). A general search engine gives none of that
reliably. Tavily could still be a candidate for the `SolutionSearch` seam, which
is looking for tools and repositories on the open web rather than papers, but
this repository shows nothing about how well it does that.

**Running two identical search calls in parallel.** `search_web` and
`search_web2` double the cost of the query-writing model call and usually fetch
the same documents
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
Against a monthly spending cap this is pure waste.

**The free-text report assembly.** `finalize_report` reconstructs structure by
splitting strings the model was asked to produce
([src/utils/nodes.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/nodes.py)).
Fynd already solves this with structured output into `ProposalDraft`, which has
named fields for `title`, `problem`, `how_it_differs` and `getting_started`
(`src/fynd/adapters.py`). Asking the model for a Markdown document and then
parsing it back is the version of this that breaks.

**A single `gpt-4o` for everything, hard-coded in a module-level global**
([src/utils/models.py](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/src/utils/models.py)).
Fynd's four model methods have very different jobs. `plain_summary` rewrites one
sentence. `find_gap_sentences` reads a whole paper. Pricing them the same is the
kind of thing a spending cap notices.

## Summary of defects found

These are worth knowing if anyone ever runs this repository.

1. No licence file, despite a README claiming MIT
   ([tree listing](https://api.github.com/repos/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/git/trees/main?recursive=1)).
2. Unresolved git conflict markers left in `README.md`
   ([README.md](https://raw.githubusercontent.com/Mohamad-Hachem/LangGraph_Research_Assistant_Agent/main/README.md)).
3. `str.strip("## Insights")` in `finalize_report` strips characters, not a
   prefix.
4. The `"Thank you so much for your help"` check in `route_messages` misses the
   exclamation mark the prompt asks for.
5. `should_continue`'s `"perfect"` branch is unreachable, because
   `human_feedback` already normalized that word to `None`.
6. `human_feedback_update` subscripts a `TypedDict` class and would raise if
   called. It is wired into no graph.
7. `save_interview` is defined twice in `nodes.py`, and
   `intro_conclusion_instructions` is defined twice in `prompts.py`.
8. `src/utils/tools.py` is a dead copy of the two search functions already in
   `nodes.py`, imported by nothing.
9. `SearchQuery.search_query` is typed `str` with a default of `None`.
10. The `langgraph-cli[inemem,inmem]` extra in `pyproject.toml` contains a typo.
11. No tests exist anywhere in the tree.
