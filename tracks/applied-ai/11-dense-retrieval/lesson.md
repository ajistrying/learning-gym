# Dense retrieval: embeddings, brute force, and LSH

**Why this exists.** BM25 (exercise 10) only matches words that appear in both the query and the
document. Users don't write like your docs: they ask "how long until my money comes back" and the
article says "refunds appear in 5 to 10 business days". **Dense retrieval** maps every text to a vector
(an **embedding**) so that texts with similar meaning end up close together, then answers a query by
finding its nearest vectors. That's two problems: getting good vectors (a model's job) and finding
neighbours fast (your index's job). This exercise is mostly about the second, with an offline stand-in
for the first.

## First principles

**Embeddings.** An embedding model turns text into a fixed-length vector of floats, e.g. 1,024 numbers.
It's trained so that a question and the passage that answers it get similar vectors. You embed every
chunk once at indexing time and every query at search time, with the **same model** (vectors from two
models are not comparable).

**Similarity.** Use **cosine similarity**, `a.b / (|a| |b|)`: 1 for the same direction, 0 for unrelated,
-1 for opposite. If you **normalize** every vector to length 1 once, cosine is just the dot product, which
is what every vector database computes in its inner loop. Most embedding APIs already return unit
vectors; normalize anyway, it's cheap insurance.

**Exact search (flat index).** Score the query against every stored vector, keep the top k. It's O(n·d)
per query and gives the *exact* answer. With numpy that's on the order of 10 ms for 100k x 1,024 dims; it's fine far longer
than people expect.

**Approximate nearest neighbours (ANN).** At millions of vectors you give up exactness for speed. The
idea you'll build is **random-hyperplane LSH** (locality-sensitive hashing):

- Draw a random hyperplane through the origin (a random gaussian vector `p`). Every vector falls on one
  side: bit = `p.v >= 0`. Two vectors at angle θ get *different* bits with probability θ/π. Similar
  vectors usually agree.
- Use `n_bits` hyperplanes: the bits form a bucket key. Vectors in the same bucket are probably close.
  More bits = smaller buckets = fewer candidates, but more true neighbours land in a different bucket.
- Use `n_tables` independent sets of hyperplanes. A query checks its bucket in every table; a neighbour
  only needs to collide once. More tables = higher recall, more memory and work.
- Score the candidates exactly and return the top k.

```
table 0 key: 1 0 1 1 0 0 1 0   -> bucket 0b10110010 = 178 -> [17, 942, 1303, ...]
table 1 key: 0 0 1 0 1 1 1 0   -> bucket 46             -> [17, 88, 2290, ...]
candidates = union of all buckets  -> exact cosine on ~5% of the index
```

**Measure recall@k.** An ANN index is only as good as how often it finds what brute force finds:
`recall@k = |approx_top_k ∩ exact_top_k| / k`. Always report it next to latency. "10x faster" with 60%
recall is a bug, not an optimization.

## Worked example

Vectors `east = (1, 0)`, `north = (0, 1)`, `northeast = (3, 3)`, `west = (-2, 0)`, query `(10, 1)`.
Normalized: `northeast = (0.707, 0.707)`, query `≈ (0.995, 0.0995)`. Dot products: east 0.995,
northeast 0.774, north 0.0995, west -0.995. Top 2: `east`, `northeast`. Note `northeast`'s raw length
(4.24) played no part: that's what normalization buys you.

On this exercise's test data (3,000 clustered vectors, 32 dims), 8 bits x 8 tables finds ~96% of the true
top 10 while scoring ~6% of the vectors; 8 bits x 1 table drops to ~35% recall.

## Your task (`exercise.py`)

`embedder.py` (read-only) defines the `Embedder` protocol (`dim`, `embed(texts) -> list[vector]`) and
`HashingEmbedder`, a deterministic offline stand-in: it hashes words and character trigrams into 1,024
buckets, so "refund", "refunds" and "refunded" end up close. It does *not* understand meaning ("customer
overpaid" won't find the overpayments section). Real models do; the code you write doesn't change.

- `normalize(v)`: unit-length copy; `ValueError` for an all-zero vector. `cosine(a, b)`.
- `FlatIndex()`: `ids`, `vectors` (stored normalized). `add(ids, vectors)` (`ValueError` if the lengths
  differ), `len()`, `search(query, k=10) -> [(id, cosine), ...]` sorted by score descending, ties by id.
- `LSHIndex(dim, n_bits=8, n_tables=8, seed=0)`: random hyperplanes from `random.Random(seed)` (gaussian
  entries), same `add` / `len` / `search` contract. `search` unions the query's bucket from each table,
  sets `self.last_candidates` to the number of distinct candidates, and ranks them by exact cosine. Same
  seed -> same results.
- `recall_at_k(approx_ids, exact_ids)`: fraction of `exact_ids` present in `approx_ids` (1.0 if
  `exact_ids` is empty).

Tests check exact results on toy vectors, top-1 hits on the Ledgerly corpus with `HashingEmbedder`, and
LSH on 3,000 clustered vectors: mean recall@10 >= 0.85, at most 20% of the index scanned per query, the
knobs moving recall and candidates in the right direction, and LSH beating brute force on time.

## In production

- **Which model.** Anthropic doesn't offer an embeddings model; its embeddings guide points to **Voyage AI**
  (`voyage-4`, `voyage-4-large`, `voyage-4-lite`, plus domain models like `voyage-code-4`). Other options:
  OpenAI `text-embedding-3-small/large`, Cohere Embed, Google's Gemini embeddings, or open models run
  locally (BGE, E5, `all-MiniLM-L6-v2` through sentence-transformers). Pick with an eval on *your*
  queries (exercise 12), not a leaderboard.
- **Query vs document.** Many models want to know which side a text is on (Voyage's
  `input_type="query"` / `"document"`). Mixing them up quietly costs recall.
- **Dimensions and memory.** Voyage 4 defaults to 1,024 dims and can return 256/512/2,048
  (Matryoshka: a prefix of the vector is itself a usable embedding). 1M chunks x 1,024 float32 = 4 GB;
  int8 or binary quantization cuts that 4-32x at a small recall cost.
- **Cost.** Embedding is cheap next to generation: at the time of writing Voyage lists `voyage-4` at
  $0.06 per million tokens, so this whole corpus (~10k tokens) costs a fraction of a cent. The real cost
  is re-embedding everything when you change model or chunker; store the model name with each vector.
- **Indexes.** Under ~100k vectors, brute force with numpy/FAISS `IndexFlatIP` is fine. Above that: HNSW
  (graph-based, the default in pgvector, Qdrant, Weaviate, OpenSearch), IVF (k-means clusters, probe the
  nearest few), and product quantization for memory. LSH is the easiest to understand but rarely the
  best performer today.
- **Batch and cache.** Embed documents in batches (APIs accept many texts per call), cache query
  embeddings for repeated queries, and handle rate limits with retries like any API (exercise 07).

## What an interviewer would probe

- Why normalize, and when would you not? (Cosine vs dot product; some models are trained for dot
  product with meaningful norms, so follow the model card.)
- How does LSH work, and how do bits and tables affect recall and latency?
- How do you evaluate an ANN index? (recall@k vs brute force on real queries, p50/p99 latency, memory,
  build time.)
- HNSW vs IVF vs flat: when each? (Flat: small or needs exactness. IVF: huge, batch, GPU. HNSW: low-latency
  online search, more memory.)
- What happens when you switch embedding models? (All vectors must be recomputed; run both indexes side
  by side and compare on your eval set before cutting over.)
- Why do embeddings miss exact identifiers like `E1042`? (They're trained on meaning; rare tokens get
  smeared, which is why exercise 12 fuses dense with BM25.)

## How this connects

The LSH tables are hash maps from bucket key to positions (**dsa/06-hash-map**), and keeping the best k
scores is **dsa/32-top-k-frequent**; hashing items to buckets so that similar ones collide is the
opposite goal of the uniform spreading in **dsa/82-consistent-hashing**, with the same machinery.
**dsa/09-trie** is the other way to share work between similar keys (common prefixes). You embed the
chunks from **09**; **10** is the lexical half; **12** fuses both rankings and measures them on labeled
queries.
