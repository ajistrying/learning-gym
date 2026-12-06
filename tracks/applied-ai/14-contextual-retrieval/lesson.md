# Contextual retrieval and query rewriting

**The problem.** Chunking (stage 09) cuts a guide into pieces, and a piece often loses its subject. The
paragraph that answers "how many guests can we have?" says *"Each paid seat on the Team plan covers up to
10 of them"*: no "guest" anywhere. BM25 can't match a word that isn't there, and an embedding of that
paragraph is about seats and caps, not guests. The same problem shows up on the query side: in a
conversation the user asks *"How many of them can we have?"*, and "them" only means something with the
previous turns.

Both fixes use the model to put the missing words back, once at index time and once at query time.

## Contextual retrieval (index time)

Anthropic's *Contextual Retrieval* recipe: for every chunk, give the model the **whole document** and the
chunk, ask for a short context that situates the chunk, and index `context + chunk` (for BM25 *and*
embeddings). In their experiments this cut top-20 retrieval failures by 49% (BM25 + embeddings), and 67% with
reranking on top.

```
for chunk in split(doc):                      # one call per chunk
    request = system + <document>doc</document> [cache_control]  +  <chunk>chunk</chunk>
    context = model(request)                   # "This chunk is from the guide on guest accounts..."
    index(context + "\n\n" + chunk)
```

**Prompt caching makes it affordable.** Every call for a document repeats the same long prefix (system
prompt + document). Mark the document block with `cache_control: {"type": "ephemeral"}` and keep everything
before it byte-identical: the first call writes the cache (`cache_creation_input_tokens`, ~1.25x price), the
rest read it (`cache_read_input_tokens`, ~0.1x). The varying chunk goes **after** the breakpoint. Prefixes
under the model's minimum (512 tokens on Haiku 5.5) silently don't cache, which is why the recorded requests
carry a fuller system prompt. In the fixtures, call 1 for a guide writes 668 tokens and calls 2-4 read them.

## Query rewriting and expansion (query time)

Rewrite the last user message into standalone search queries using the conversation, and ask for a few
variants (different words for the same need). Search each, fuse with reciprocal rank fusion (stage 12).
Cheap (one small call per turn), and it fixes the most common chat-RAG failure: retrieving with
"what about them?".

## Measure it
A change to retrieval is a hypothesis until a labeled set says otherwise. `labeled_queries.json` pairs
realistic queries with the chunk that answers them. Recall@k (is the gold chunk in the top k?) and MRR (how
high?) before vs after. On the recorded contexts you should see recall@1 go from 2/9 to 7/9. Note recall@3
barely moves here: with 12 chunks, top-3 is a quarter of the corpus. Pick k to match what your generator
actually reads.

## Your task (`exercise.py`)
`split_guide`, `text_of`, the two system prompts and `retrieval.py` (BM25, `rrf`) are given; the corpus is
`guides.json` (three long guides) and the labeled set is `labeled_queries.json`.
1. `situate_request(document, chunk)`: two text blocks, the document one cached.
2. `contextualize(client, guide)` -> (chunks with `"context"`, raw messages); `cache_read_share(messages)`.
3. `with_context`, `recall_at_k`, `mrr`, `retrieval_gain(plain, contextual, labeled, k)`.
4. `rewrite_request(history, followup)`, `parse_queries(text)`, `multi_query_search(index, queries, k)`,
   `rewrite_and_search(client, index, history, followup, k)` (fall back to the raw message if no queries parse).

## In production
- Contextualize in a batch job (Message Batches halve the price) and store contexts keyed by a hash of
  document, chunk, prompt version and model, so re-indexing reuses them.
- When a document changes, all of its chunks need new contexts: the context depends on the whole document.
- Show users the original chunk text, never the generated context; the context is for search only.
- Query rewriting adds a model call to every turn's latency; skip it for the first turn or when the
  message has no pronouns or references (a cheap heuristic), and cap the number of expanded queries.
- Log the rewritten queries: they are the best debugging signal when a chat answer was poorly grounded.

## What an interviewer would probe
1. Why does a chunk retrieve badly on its own? Name three cheaper fixes before an LLM call per chunk.
2. Walk through the cost of contextualizing a 10,000-document corpus, with and without caching.
3. Where exactly do you put the cache breakpoint, and what silently breaks caching?
4. How do you prove contextual retrieval helped, and on what metric and k?
5. Query rewriting can drift from what the user meant. How would you detect and limit that?

## How this connects
Applied-ai 09 (chunking) created the context loss this fixes, 10-11 are the BM25 and dense indexes that
consume the contextualized text, and 12's RRF fuses the expanded queries. Stage 15 turns this ad-hoc
before/after into an evaluation harness with a regression gate. LangGraph 24 (context engineering) is the
same idea on the agent side: decide what text the model needs to see; LangGraph 29 is the eval pattern.
