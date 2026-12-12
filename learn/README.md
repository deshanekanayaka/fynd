# Concepts, run on Fynd's own data

One script per concept the tickets name. Each one reads data this project already
holds, prints real numbers, and writes nothing. None of it is part of Fynd, and
nothing in `src/fynd` imports it.

The point is to argue with the numbers. A formula you read is a formula you
forget. A number you watched change on your own papers is one you can reason
about in a design conversation.

## Run them

    .venv/bin/python learn/bm25.py

## What exists

| Script | Concept | Where the ticket needs it |
|---|---|---|
| `bm25.py` | Keyword search, and its three parts: word rarity, repeated mentions with diminishing returns, and chunk length | #32 measures the paper search against this baseline, and #33 fuses it with vector search |

## What comes next

- Recall@k, hit rate@k, precision@k, nDCG and MRR, over the 60 graded papers in
  `eval/golden/`. The one measure #32 prints, worked by hand first.
- Reciprocal rank fusion, over two real rankings of the same five papers, so the
  constant 60 stops being magic. #33.
- Chunking, over one real paper. What a fixed window cuts in half, what the
  headings in the arXiv version save, and the case where two words a reader
  needs land in different chunks. #29.
- Entailment, over the real gap sentences the pipeline found. The cheap word
  overlap answer, then what a model says about the same pairs. #9.
- Sentence embeddings, once #29 picks a provider. Anthropic serves no embedding
  model, and a local library is a large dependency to add for one lesson.
