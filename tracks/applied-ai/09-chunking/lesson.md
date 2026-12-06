# Chunking: fixed windows vs document structure

**Why this exists.** Retrieval-augmented generation (RAG) answers a question by finding the few passages
that matter and putting them in Claude's prompt. "Passage" is the key word. You can't retrieve whole
documents: a 40-page manual matches every query a little and blows your token budget. You can't retrieve
single sentences either: "It takes 5 to 10 business days" means nothing without the sentence before it.
**Chunking** cuts documents into pieces that are small enough to match one idea and big enough to make
sense on their own. Every later stage (lexical search, embeddings, reranking, the answer itself) only
ever sees chunks, so a bad chunker caps the quality of everything downstream.

## First principles

**Fixed-size windows.** Slide a window of `size` characters (or tokens) over the text, stepping
`size - overlap` each time. It's simple, fast, and gives predictable sizes. It also cuts mid-sentence,
mid-word and mid-code-block. **Overlap** is the usual patch: a sentence cut at a boundary appears whole in
at least one of the two neighbouring chunks, as long as it's shorter than the overlap. The cost is
duplicated text in the index (overlap/size extra) and near-duplicate results.

```
text:    abcdefghij      size=4, overlap=1, step=3
chunks:  abcd
            defg
               ghij      <- stop: this window reached the end
```

**Structure-aware chunking.** Documents already tell you where ideas start and stop: headings,
paragraphs, list items, code fences. Split on those boundaries first, then **pack** consecutive small
blocks together until a size limit, never across a heading. Code blocks are **atomic**: half a function
is worse than a slightly oversized chunk. Only a block that is too big on its own (a 2,000-character
paragraph) gets cut further, at whitespace.

**Metadata is half the value.** Each chunk keeps the `doc_id`, its position, and the **section path**
(`"Refund a customer payment > Fees on refunds"`). You'll use it for citations ("from *Refunds*, section
*Fees*"), filtering ("only billing articles"), deduplication (collapse several chunks of the same doc),
and to rebuild context (show the neighbouring chunk). Character **offsets** (`start`, `end`, with
`text == doc[start:end]`) let you highlight the exact passage in the source and re-chunk without drift.

## Worked example

~~~markdown
# Webhooks                      <- heading: section "Webhooks"
                                  
Intro paragraph about webhooks.
                                  
## Setup                         <- heading: section "Webhooks > Setup"
                                  
Add an endpoint.                 <- one paragraph (two lines, no blank line between)
It must use HTTPS.
                                  
```python                        <- code fence: one block, even with a blank line
# this is a comment, not a heading   and a "#" line inside
...
```
~~~
```

With `max_chars=200` that becomes 2 chunks for the first two sections: `"# Webhooks\n\nIntro paragraph..."`
(section `Webhooks`) and `"## Setup\n\nAdd an endpoint.\n...```"` (section `Webhooks > Setup`). With
`max_chars=40` the blocks no longer fit together, so each becomes its own chunk, and the ~90-character
code block stays whole anyway.

**Measure, don't guess.** Look at the size distribution of what you produced. On this exercise's corpus
(49 articles, mean 608 chars), structure chunking at 400 gives about 157 chunks with a median of 170
characters and p95 of 339; fixed 400/50 windows give 100 chunks, most exactly 400. Tiny chunks (a lone
heading) and huge ones (a 3,000-character table) are both retrieval bugs waiting to happen.

## Your task (`exercise.py`)

`corpus.json` (read-only, shared with the next exercises) holds 49 help-center articles for *Ledgerly*,
a fictional invoicing product: `{"id", "title", "category", "updated", "body"}`, `body` in Markdown.

- `Chunk(doc_id, chunk_id, text, start, end, section)`: given. `chunk_id = f"{doc_id}#{i}"`, `i` from 0
  per document. Always `text == doc[start:end]`.
- `fixed_chunks(doc_id, text, size, overlap)`: windows `[start, min(start+size, len))`, starting at 0 and
  stepping `size - overlap`. Stop after the first window that reaches the end of the text. Empty text ->
  `[]`. `ValueError` unless `size > 0` and `0 <= overlap < size`. `section` is `""`. No trimming.
- `structure_chunks(doc_id, text, max_chars)`:
  - **Blocks:** a heading line (`#` to `######`, a space, a title); a fenced code block from a line
    starting with ```` ``` ```` to the next such line, inclusive (an unclosed fence runs to the end);
    a paragraph = consecutive non-blank lines that are not headings or fences. Blank lines separate
    blocks. Each block's span is trimmed of surrounding whitespace.
  - **Section:** heading titles from the outermost level down, joined with `" > "`. A heading of level
    L replaces any open heading of level >= L. The heading block itself belongs to its new section.
    Text before any heading has section `""`. Lines inside code never count as headings.
  - **Packing:** a block is appended to the current chunk when it is not a heading, it has the same
    section, and `block_end - chunk_start <= max_chars`. Otherwise the current chunk is closed and the
    block starts a new one (so a heading always starts a chunk).
  - **Oversized:** a code block longer than `max_chars` becomes one chunk anyway. A paragraph longer than
    `max_chars` becomes its own run of chunks: from `pos`, cut at the last whitespace character in
    `text[pos : pos+max_chars+1]` (or hard-cut at `pos+max_chars` if there is none), trim, skip the
    whitespace, repeat.
- `size_stats(chunks)`: `{"count", "min", "max", "mean", "p50", "p95"}` over `len(c.text)`.
  Percentile p is the nearest-rank value `sorted_sizes[max(1, ceil(p/100 * n)) - 1]`. Empty input gives
  zeros (`mean` 0.0).

## In production

- **Count tokens, not characters.** Embedding models and Claude have token limits; 400 characters is
  ~100 English tokens but far more in code or Japanese. Use the model's tokenizer (or Claude's
  `count_tokens`) for limits. Typical chunk sizes are 200-800 tokens with 10-20% overlap; tune on your
  eval set (exercise 12), not on vibes.
- **Real documents are messier:** PDFs lose structure (use a layout-aware parser), HTML has navigation
  junk, tables need row-aware splitting, and slide decks have one idea per slide. Most teams end up with
  a recursive splitter: try headings, then paragraphs, then sentences, then characters.
- **Contextual headers.** A chunk like "It takes 5-10 business days" retrieves poorly. Prepending the
  document title and section path before embedding helps a lot; Anthropic's *Contextual Retrieval*
  goes further and has Claude write a short context per chunk (a later exercise in this module).
- **Small-to-big retrieval.** Index small chunks for precise matching, but hand Claude the parent section
  (via offsets/metadata) for enough context to answer.
- **Re-chunking is a migration.** Changing chunk size changes every chunk ID and embedding. Version your
  chunker and store `chunker_version` with each chunk.

## What an interviewer would probe

- Why not embed whole documents? (One vector can't represent many topics; long context dilutes the
  match; you pay to stuff irrelevant text into the prompt.)
- How do you pick chunk size and overlap? (Start from the embedding model's sweet spot and the shape of
  your documents, then measure recall@k on labeled queries.)
- What breaks with overlap? (Duplicate results, inflated index, near-identical chunks crowding top-k;
  dedupe by doc or use MMR.)
- How do you keep citations exact after chunking? (Offsets into the source, stored with the chunk.)
- How would you chunk code, tables, or chat transcripts? (By function/class, by row groups with the
  header repeated, by turn or conversation window.)

## How this connects

Chunks are the units that every next exercise indexes: BM25 over chunk text (**10**), embeddings of
chunks (**11**), hybrid ranking with metadata filters on `section`/`category` (**12**), and contextual
headers plus generation with citations from offsets (**13-16**). The block parser is the same
line-by-line state machine you write for tokenizers; storing chunks by ID is a hash map
(**dsa/06-hash-map**), and the p50/p95 stats are the same order statistics as **dsa/32-top-k-frequent**.
