# Capstone (leveled): a docs assistant end to end

## The format
One spec in 4 levels, like a timed progressive assessment: the class you write at level 1 is the class
you extend at level 4. `gym check` stops at the first failing level (`TestLevel1` .. `TestLevel4`). Make
level 1 pass before you read level 2.

Everything you built in stages 09-15 goes behind one class, `DocsAssistant(client, docs, config)`, with the
knobs a team actually tunes in `Config`: `k`, `chunk_size`, `overlap`, `hybrid`, `model`, `max_tokens`.
`retrieval.py` (BM25, a trigram stand-in for embeddings, `rrf`, `chunk_words`) and `docs.json` are
read-only. `SYSTEM_PROMPT`, `CITATION`, `NUMBER`, `PRICES`, `Config` and `Answer` are given.

## The spec

### Level 1: ingest, chunk, index, retrieve (~15 min)
- `DocsAssistant(client, docs, config=None)`: store docs by id (your own copy), split each with
  `chunk_words(text, chunk_size, overlap)` into `self.chunks`, a list of
  `{"id": "kb-01#0", "doc_id": "kb-01", "title", "text"}` in document order, and build a BM25 index.
- `retrieve(query) -> list[dict]`: the top `config.k` chunk dicts, best first.

### Level 2: hybrid and freshness (~10 min)
- With `config.hybrid`, fuse the top 20 of BM25 and of `TrigramIndex` with `rrf` and keep the first `k`.
  It fixes "How long do invitations stay valid?" (BM25 prefers the export article that says "valid for
  72 hours") and survives typos that BM25 can't match at all.
- `upsert_document(doc)` adds or replaces a document; `remove_document(doc_id) -> bool`. Retrieval must
  reflect both immediately.

### Level 3: grounded answers with cost (~20 min)
- `build_request(question, chunks)`: stage 13's request, citing chunk ids like `[kb-11#0]`.
- `ask(question) -> Answer(text, citations, refused, issues, retrieved_ids, cost_usd, usage)`. Issues, in
  order: `unknown_citation:<id>`, `no_citations`, `unsupported_number:<n>` (numbers in the whole answer
  that are in none of the cited chunks, sorted), then `truncated` if `stop_reason == "max_tokens"`. A
  refusal has no issues except `truncated`.
- `usage` holds the four token counts; `estimate_cost(model, usage)` prices them: input and output at
  `PRICES`, cache writes at 1.25x and cache reads at 0.1x the input price. Unknown model -> `KeyError`.

### Level 4: built-in evaluation (~15 min)
- `evaluate(cases)` where each case is `{"id", "question", "gold_doc_ids"}`: `ask` each one and report
  per-case `recall` (share of gold **documents** among the retrieved chunks' documents, `None` without
  gold), `refusal_ok`, `grounded` (no issues), `cost_usd`, plus the means `recall` (skipping `None`),
  `refusal_accuracy`, `grounded_rate`, `mean_cost_usd`.

## Design review: what you'd discuss after the code works

**Latency budget.** A typical target is ~1-2 s to first token. Retrieval (BM25 in memory, an ANN lookup)
is milliseconds; reranking adds tens to hundreds; the model call dominates. Levers: a smaller model,
fewer and shorter chunks (input tokens cost time too), streaming the answer, and running the query
rewrite (stage 14) only when the message needs it.

**Caching.** Three different caches: prompt caching for a stable prefix (system prompt, tool definitions;
retrieved chunks change per question, so they rarely hit); an answer cache keyed by normalized question
+ index version (invalidate on re-index); and an embedding cache for repeated queries. Every cache key
must include the tenant.

**Freshness and re-indexing.** Docs change. Use upserts from webhooks or a scheduled diff (by content hash)
and **deletes**, not just additions, so removed or corrected articles stop being cited. Version the index,
build the new one beside the old, run the eval (stage 15), then swap. Contextual chunks (stage 14) must be
regenerated when their document changes.

**Multi-tenant isolation.** One customer's chunks must never answer another's question. Enforce it in the
retrieval layer (separate index or a mandatory partition key that callers can't omit), test it with a
canary phrase that exists only in tenant B, and scope caches, logs and eval sets per tenant.

**PII.** Help-center docs are usually public, but tickets and internal wikis are not. Decide at ingestion:
redact, restrict by the asking user's permissions (document-level ACLs checked at retrieval time), or don't
index. Logs of questions and answers are PII too: retention limits and deletion on request, across chunks,
caches and logs.

**Cost.** `estimate_cost` per query, aggregated per tenant and per day; alert on drift. At Haiku prices
generation is rarely the big line item; re-indexing with an LLM call per chunk can be.

## What an interviewer would probe
1. Walk through one question end to end. Where does each millisecond and each cent go?
2. Which knob would you tune first if recall is fine but answers are wrong? If answers are right but slow?
3. A doc was deleted yesterday and the assistant still quotes it. Where are all the places it can live?
4. How do you guarantee tenant A never sees tenant B's content, and how do you test it?
5. When would you not build RAG at all (put the whole corpus in the prompt, or use fine-tuning)?

## How this connects
This wires together applied-ai 09 (chunking), 10-12 (BM25, dense, hybrid + RRF), 13 (grounded answers and
validation), 14 (what to do when retrieval misses context) and 15 (evaluation). LangGraph 24 (context
engineering) is the same budget question on the agent side, and LangGraph 29 is how you'd gate changes
to this assistant in CI, as stage 15 does.
