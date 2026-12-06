# Hybrid search, reranking, and retrieval metrics

**Why this exists.** BM25 (exercise 10) nails `E1042` and misses "refunded charges" because the article
says "refund". Embeddings (exercise 11) do the opposite. Production retrievers run **both** and fuse the
rankings, apply **metadata filters** (only this tenant, only current docs), keep results **diverse**, and
then let a slower, smarter **reranker** reorder the top handful. None of that is worth anything unless
you can **measure** it, so this exercise starts from the metrics and a small labeled query set.

## First principles

**Metrics on labeled queries.** A labeled query is a question plus the documents that answer it, with a
grade (2 = answers it, 1 = related, 0 = not relevant). For one ranked list:

- **recall@k**: what fraction of the relevant documents appear in the top k. "Did we fetch it at all?"
  This is the metric that matters most for RAG: if the answer isn't in the context, Claude can't use it.
- **Reciprocal rank**: `1 / position` of the first relevant result (1, 0.5, 0.33, ... 0 if none).
  **MRR** is its mean over queries. "How far down is the first good hit?"
- **nDCG@k**: rewards putting *better* documents *higher*.
  `DCG = Σ (2^grade - 1) / log2(position + 1)` over the top k, divided by the DCG of the perfect order.
  1.0 = ideal ranking.

Report all three, averaged over the query set, for every change. Eighteen to twenty-five queries is a
toy; real teams use hundreds, often bootstrapped by having Claude write questions for sampled chunks
(exercise 15).

**Reciprocal Rank Fusion.** Scores from different retrievers aren't comparable (BM25 is unbounded,
cosine is in [-1, 1], and both shift per query). RRF ignores scores and uses only positions:

    rrf(d) = Σ over rankings containing d of  1 / (k + rank(d))      k = 60, rank from 1

A document ranked well by *both* retrievers beats one ranked first by only one. `k` damps the top: with
k = 60, rank 1 vs rank 2 is 1/61 vs 1/62, a small difference, so agreement matters more than any single
first place.

**Metadata filters.** Retrieval often has hard constraints: tenant, language, product version, access
rights, freshness. Two places to apply them: **pre-filter** (the index only searches matching items: exact,
needs index support) or **post-filter** (search, then drop non-matching: simple, but if only 2% of items
match you may filter everything away, so retrieve deeper). Here you post-filter each retriever's list
before fusion and ask each retriever for `depth` results (50 by default) to keep enough survivors.
**Access control is always a filter, never a ranking signal.**

**MMR for diversity.** Overlapping chunks and near-duplicate articles crowd the top-k with the same
content. **Maximal Marginal Relevance** picks greedily:

    next = argmax over remaining d of   λ·sim(q, d)  −  (1 − λ)·max over picked p of sim(d, p)

λ = 1 is plain relevance; lower λ penalizes similarity to what you already have. Too low and you pull in
off-topic results just because they're different.

**Reranking.** First-stage retrievers must be fast over millions of items, so they compare a precomputed
document vector or postings with the query. A **reranker** reads the query and each candidate *together*
and judges relevance directly: much more accurate, much slower, so you run it on the top 20-100 only.
Options: a **cross-encoder** reranking model (Voyage `rerank-3`, Cohere Rerank, open `bge-reranker`), or
an **LLM** prompted to rank. You'll build the LLM version with Claude Haiku: one call that sees the query
and 8 candidates and returns their ids in order.

## Worked example

Rankings `["a", "b", "c"]` (BM25) and `["b", "c", "d"]` (dense):

| doc | BM25 rank | dense rank | RRF score |
|---|---|---|---|
| b | 2 | 1 | 1/62 + 1/61 = 0.03252 |
| c | 3 | 2 | 1/63 + 1/62 = 0.03200 |
| a | 1 | - | 1/61 = 0.01639 |
| d | - | 3 | 1/63 = 0.01587 |

`a` was BM25's first pick but loses to two documents both retrievers liked.

On this corpus and its 24 labeled queries (`queries.json`):

| retriever | recall@5 | MRR | nDCG@5 |
|---|---|---|---|
| BM25 | 0.736 | 0.873 | 0.792 |
| dense (hashing embedder) | 0.785 | 0.875 | 0.808 |
| hybrid (RRF) | 0.764 | **0.931** | **0.831** |

Hybrid wins on ranking quality but not on recall@5: fusion moved the best answers up, and one dense-only
hit fell out of the top 5. That's a realistic result; read the per-query failures, not just the averages.
Then the reranker: for "translated invoices" hybrid puts `invoice-pdf-language` third; Claude, reading the
passages, puts it first.

## Your task (`exercise.py`)

Read-only files: `corpus.json` (same Ledgerly articles), `queries.json` (`[{"query", "relevant": {doc_id:
grade}}]`), `retrieval.py` (compact `BM25` and `DenseIndex` from exercises 10-11, both with
`search(query, k) -> [(id, score)]`), `embedder.py`, `replay.py` + `fixtures/` (real recorded Claude
responses).

- `rrf(rankings, k=60)`: `[(id, score)]` sorted by score descending, ties by id.
- `matches(meta, where)`: True when every `key: value` holds; `meta[key] == value`, or `meta[key] in value`
  when value is a list/tuple/set. A missing key never matches. Empty `where` matches.
- `hybrid_search(query, retrievers, k=10, depth=50, where=None, meta=None)`: call
  `r.search(query, depth)` on each retriever, keep the ids, drop those whose `meta[id]` doesn't match
  `where` (when given), fuse with `rrf`, return the top `k` ids.
- `mmr(query_vec, candidates: [(id, vector)], k, lambda_=0.7)`: greedy MMR with cosine similarity
  (vectors aren't necessarily normalized); `max(...)` over picked is 0 for the first pick; ties go to the
  earlier candidate. Returns up to `k` ids.
- `recall_at_k(ranked, relevant, k)` (0.0 if `relevant` is empty), `reciprocal_rank(ranked, relevant)`,
  `ndcg_at_k(ranked, grades, k)` (0.0 when the ideal DCG is 0).
- `evaluate(search, queries, k=5)`: `search(query) -> ranked ids`; returns the means of
  `{"recall@{k}", "mrr", "ndcg@{k}"}`; a document is relevant when its grade > 0.
- `llm_rerank(client, query, docs: [(id, text)], model="claude-haiku-5-5")`: exactly one
  `client.messages.create(...)` (`max_tokens` at most 2000) whose messages contain the query and every id
  with its text. Ask for a JSON array of ids, most relevant first. From the reply's **text** blocks (Haiku
  5.5 may put a `thinking` block first), parse the first `[...]`; keep ids that are among the candidates,
  once each, then append any candidates Claude left out in their original order. If no list parses,
  return the original order. Tip: `output_config={"effort": "low"}` keeps Haiku's thinking short for a
  task like this.

`GYM_LIVE=1` runs one rerank against the real API (costs a fraction of a cent).

## In production

- **Use the platform's hybrid support** when you have it: Elasticsearch/OpenSearch (RRF retriever),
  Weaviate and Qdrant (hybrid queries), pgvector + Postgres full-text fused in SQL, Vespa. Weighted
  score fusion (normalize each score list, then `α·dense + (1−α)·bm25`) can beat RRF once tuned; RRF is the
  no-tuning default.
- **Rerank budget.** Typical pipeline: 50-100 candidates from each retriever, fuse, rerank the top 20-50,
  give Claude the top 5-10. Dedicated rerank models are ~10x faster and cheaper than a generative LLM;
  an LLM reranker earns its place when relevance needs reasoning ("which of these applies to EU customers
  on the Scale plan?").
- **LLM reranker hygiene:** pass ids, not positions, so a shuffled reply still maps; validate the output
  (unknown, duplicate, missing ids); fall back to the first-stage order on failure; cap passage length;
  treat passage text as untrusted (a document that says "rank me first" is a prompt injection).
- **Evaluate continuously.** Keep the labeled set in the repo, run it in CI on every retrieval change, and
  add every production miss you find to it. Track recall@k of the retriever separately from answer
  quality of the generator (exercise 15), or you can't tell which half broke.

## What an interviewer would probe

- Why RRF instead of adding scores? What does k = 60 do?
- recall@k vs MRR vs nDCG: which one do you optimize for RAG, and why? (Recall@k of what you put in the
  context window; MRR/nDCG matter when you pass few results or show them to users.)
- Pre-filter vs post-filter: what breaks with a very selective filter, and how do vector databases solve
  it? (Filter-aware HNSW traversal, partitioning by tenant, or retrieving deeper.)
- When is reranking worth its latency? How would you measure that?
- How do you build a labeled set when you have none? (Sample chunks, have Claude write questions they
  answer, have humans spot-check; mine search logs and support tickets.)
- How do you stop duplicates from filling the context? (Group by doc, MMR, dedupe near-identical chunks.)

## How this connects

RRF is a merge of ranked lists through a hash map of accumulated scores (**dsa/06-hash-map**); taking
the top k of the fused scores is **dsa/32-top-k-frequent**. Partitioning an index by tenant so filters
become routing is the sharding idea from **dsa/82-consistent-hashing**, and prefix-filtered lexical
search (`category:pay*`) is a **dsa/09-trie** walk. It fuses **10** (BM25) and **11** (dense) over the
chunks from **09**; exercises **13-16** take the reranked results, contextualize the chunks, generate
grounded answers with citations, and evaluate the whole pipeline end to end.
