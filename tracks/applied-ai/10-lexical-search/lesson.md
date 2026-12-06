# Lexical search: BM25 and an inverted index from scratch

**Why this exists.** Before you reach for embeddings, know what plain keyword search does well, because
it does more than people expect. Users paste error codes (`E1042`), product names, API fields
(`starting_after`), and exact phrases. Embedding models blur those; a lexical index matches them exactly,
costs nothing per query, and explains itself ("matched *webhook* and *signature*"). **BM25** has been the
default ranking function of Lucene, Elasticsearch and OpenSearch for years, and it's still the first half
of most production hybrid retrievers.

## First principles

**Inverted index.** Instead of "document -> words", store "word -> documents containing it, with counts":

```
postings["cat"] = {"d1": 1, "d3": 3}
postings["dog"] = {"d2": 1, "d3": 1}
```

A query only touches the postings of its own terms. With 40,000 documents and a query of two rare words,
that's dozens of documents instead of 40,000. Search engines also compress postings, sort them by doc id
and intersect them, but a dict of dicts is the idea.

**IDF: rare words matter more.** "the" appears everywhere and says nothing; "chargeback" appears in two
articles and says a lot. With `N` documents and `n` containing the term:

    idf(t) = ln(1 + (N - n + 0.5) / (n + 0.5))

(the Lucene form: the `1 +` keeps it positive even for words in most documents).

**BM25: saturation and length normalization.** For a query `Q` and document `D`:

    score(D, Q) = sum over distinct t in Q of  idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * |D| / avgdl))

- `tf` is how often `t` occurs in `D`. As `tf` grows, the fraction approaches `k1 + 1`: the 50th mention
  of "refund" adds almost nothing (**saturation**). `k1` (typically 1.2-2.0) sets how fast; `k1 = 0` means
  presence only.
- `|D| / avgdl` compares the document's length to the average. Long documents mention everything a bit, so
  `b` (typically 0.75) scales their term frequencies down. `b = 0` turns that off.

**TF-IDF cosine**, the predecessor: weight each term `tf * idf`, treat documents and queries as sparse
vectors, rank by cosine similarity. No saturation (tf is linear), length handled only by the vector norm.
It's still a good baseline and it's the same "vector space" idea that dense retrieval (exercise 11) uses
with learned vectors.

## Worked example

Corpus: `d1 = "the cat sat on the mat"` (6 tokens), `d2 = "the dog sat"` (3), `d3 = "cat cat cat dog"` (4).
`N = 3`, `avgdl = 13/3 = 4.333`. Query `"cat"`; cat is in 2 docs.

- `idf(cat) = ln(1 + (3 - 2 + 0.5)/(2 + 0.5)) = ln(1.6) = 0.4700`
- d1: `tf = 1`, `norm = 1 - 0.75 + 0.75 * 6/4.333 = 1.2885`, score `= 0.4700 * 1 * 2.2 / (1 + 1.2 * 1.2885) = 0.4061`
- d3: `tf = 3`, `norm = 0.9423`, score `= 0.4700 * 3 * 2.2 / (3 + 1.2 * 0.9423) = 0.7510`

Three times the occurrences gives less than twice the score. That's saturation working.

## Your task (`exercise.py`)

- `tokenize(text)`: lowercase, then `re.findall(r"[a-z0-9]+", ...)`. (`"Retry-After"` -> `["retry", "after"]`.)
- `BM25(docs: dict[str, str], k1=1.2, b=0.75)` builds, in `__init__`:
  - `postings: dict[str, dict[str, int]]` (term -> {doc_id: tf}), `doc_len: dict[str, int]`,
    `n_docs`, `avgdl` (mean of `doc_len`), `k1`, `b`.
  - `idf(term)`: the formula above (`n = 0` for unseen terms).
  - `score(query, doc_id)`: BM25 over the *distinct* query tokens (a repeated query word counts once).
  - `search(query, k=10)`: `[(doc_id, score), ...]`, only scores > 0, sorted by score descending then
    `doc_id` ascending, at most `k`. **Must use the postings**: a test runs 200 queries over 40,000 docs in
    under a second.
- `TfIdf(docs)`:
  - `idf: dict[str, float]` with the smoothed `ln((1 + N) / (1 + df)) + 1`.
  - `search(query, k=10)`: cosine similarity between the query vector `{t: tf_query * idf}` and each
    document vector `{t: tf * idf}`. Ignore query terms not in the corpus. Same output format and ordering
    as BM25.

`corpus.json` is the same Ledgerly help center as exercise 09; the tests index `title + "\n" + body`.

## In production

- **Use the engine, not your own index:** Elasticsearch/OpenSearch, Postgres full-text (`tsvector`, or the
  `pg_search`/ParadeDB BM25 extension), SQLite FTS5 (`bm25()` built in), Tantivy, or `rank_bm25` in Python
  for prototypes. Writing it once is how you learn what the knobs do.
- **Analyzers matter more than k1/b:** stemming (`refunds` -> `refund`), stop words, lowercasing, splitting
  `snake_case` and `camelCase`, keeping codes like `E1042` intact. Index the same field through two
  analyzers when both exact and fuzzy matching matter.
- **Field boosts:** a match in the title is worth more than one in the footer. BM25F and per-field
  boosts handle that.
- **Index chunks, not documents** (exercise 09), but keep `doc_id` so you can group results.
- **BM25 is the baseline to beat.** Lots of teams ship embeddings that don't outperform a tuned BM25 on
  their own data. Measure both (exercise 12).

## What an interviewer would probe

- Why is an inverted index fast, and what's the worst case? (Work is proportional to the postings of
  query terms; a query of only stop words touches every document, so engines prune or cap them.)
- What do `k1` and `b` do, and when would you change them? (Saturation speed; length normalization.
  Lower `b` for corpora where long documents really are more relevant, e.g. full manuals.)
- BM25 vs TF-IDF vs embeddings: when does each win? (BM25: exact terms, codes, names, rare words, zero
  cost. Embeddings: paraphrases, synonyms, cross-lingual. Usually both: hybrid.)
- How do you update the index when a document changes? (Remove old postings, add new; real engines write
  immutable segments and merge them in the background; `avgdl` and IDF drift slowly.)
- How would you shard it? (By document; every shard scores locally with global or approximate IDF, then
  merge the top-k from each shard.)

## How this connects

The postings table is a hash map of hash maps (**dsa/06-hash-map**); taking the best `k` of many scores
is **dsa/32-top-k-frequent** (a heap of size k beats a full sort when k is small). Engines answer prefix and
autocomplete queries (`refu*`) by walking a sorted term dictionary or a trie (**dsa/09-trie**), and sharding the index by document uses the partitioning ideas of **dsa/82-consistent-hashing**. You index
the chunks from **09**; exercise **11** builds the dense half and **12** fuses both rankings.
