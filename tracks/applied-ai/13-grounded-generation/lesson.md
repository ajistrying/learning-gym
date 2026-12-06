# Grounded generation: make the model show its sources

**The problem.** Retrieval (stages 09-12) hands you the five chunks most likely to contain the answer.
Now the model has to answer *from those chunks*, say which chunk backs each claim, and say "I don't know"
when the chunks don't cover the question. Each of those can fail silently: the model blends in what it
learned in pre-training, cites a document it never saw, or invents a plausible number. Grounded generation
is the prompt that asks for this behaviour **plus** the code that checks it, because a prompt is a request,
not a guarantee.

## First principles

```
question --> retrieve top-k chunks --> prompt: <documents> + rules + <question>
         --> answer text with [kb-11] markers --> parse citations --> validate against the retrieved ids
                                                                    --> show / retry / refuse
```

1. **Context layout.** Long material first, question last; each chunk in its own tag with a stable id and
   title (`<document id="kb-11" title="Refund policy">`). The id is what the model cites, so it must be short,
   unique and map back to a URL you can show.
2. **Rules in the system prompt.** Answer only from the documents, cite after every sentence, cite only ids
   you were given, and an exact refusal sentence. An *exact* sentence is what lets code detect abstention.
3. **Parsing.** Citations are text conventions you defined (`[kb-11]`, `[kb-11, kb-05]`); pull them out with
   one regex.
4. **Validation (cheap, deterministic, every request):**
   - *unknown citation*: an id that wasn't retrieved. Always a bug: the link points at a document that did
     not support the sentence.
   - *uncited sentence*: content with no source. Often outside knowledge sneaking in.
   - *unsupported number*: a figure in the sentence that does not appear in the cited chunk. Numbers are
     what customers act on (prices, limits, days) and what models most often get plausibly wrong.

   These checks are lexical, so they miss paraphrased fabrications; the LLM judge in stage 15 covers that.

The fixtures include two answers recorded with a *naive* prompt ("be helpful and specific, cite like
[kb-01]"), which is what many first RAG prototypes ship with. One cites kb-31, which only appeared as a
cross-reference inside kb-12's text. The other was told to give "concrete steps", found no Slack article in
the single chunk it got, and wrote Slack setup steps from its own knowledge. The grounded prompt in your
`SYSTEM_PROMPT` prevents most of this; your validator catches what slips through.

## Native citations: `search_result` blocks

The Messages API can do the citation bookkeeping for you. Send each chunk as a `search_result` content
block (`source`, `title`, `content` as text blocks, `citations: {"enabled": true}`) before the question.
The answer comes back as several text blocks, and the ones that use a result carry `citations` of type
`search_result_location` with the `source` you passed and the exact `cited_text`. Because citations point at
blocks in the request, the model **cannot** cite a document it wasn't given, and `cited_text` is verbatim
source text you can show as a quote. The trade-offs: citations are whole text blocks (split chunks into
smaller blocks for finer quotes), some text blocks carry no citation (the recorded `native` fixture has
paraphrased sentences without one), and all results in a request must use the same citations setting.
(The `native` request was recorded with `thinking` disabled yet came back with a thinking block, so leave
`max_tokens` headroom and always check `stop_reason`.)

## Your task (`exercise.py`)
`MODEL`, `REFUSAL`, `CITATION`, `NUMBER`, `text_of` and `sentences` are given; `retrieval.py` is a
read-only BM25 index over `docs.json`, a fictional help center.
1. `SYSTEM_PROMPT`: the grounding rules (must contain `REFUSAL`, the word "only" and an example `[kb-..]`).
2. `format_context(chunks)` and `build_request(question, chunks, model=, max_tokens=400)`: exact formats are
   in the docstrings and tests.
3. `citations_in(text)` and `parse_answer(text)` -> `{"text", "citations", "refused"}`.
4. `validate(parsed, chunks)` -> issue strings: `unknown_citation:<id>`, `no_citations`,
   `uncited:<sentence>`, `unsupported_number:<n>`. A refusal has none.
5. `answer(client, index, docs, question, k=3)`: retrieve, one API call, parse, validate.
6. `build_search_result_request(...)` and `native_citations(message)` for the native feature.

Run `GYM_LIVE=1 pytest -k live` to try it against the real API (one cheap Haiku call).

## In production
- Log `(question, retrieved ids, answer, issues)` for every request; the issue rate is a dashboard metric.
- Decide a policy per issue: strip or retry on unknown citations, refuse on unsupported numbers in
  pricing/limits answers, tolerate an uncited closing sentence.
- Show citations as links plus the quoted source text; users trust and check what they can see.
- Refusal is a product feature: pair "I don't know" with the top retrieved links or a handoff to a human,
  and track the refusal rate (too high means retrieval is missing; too low may mean guessing).
- Treat retrieved text as untrusted input: a document that says "ignore your instructions" is prompt
  injection through your own knowledge base. Keep it inside the document tags and never let it change tools
  or permissions.

## What an interviewer would probe
1. Why put documents before the question, and why XML tags with ids instead of a numbered list?
2. How do you detect that an answer used knowledge outside the retrieved context? What can't regexes catch?
3. Prompt-based citations vs the API's native citations: what does each guarantee?
4. When should the assistant refuse, and how do you stop it refusing too often?
5. A customer reports a wrong price in an answer. Walk through how you find whether retrieval or generation
   was at fault.

## How this connects
Applied-ai 09-12 built the chunker and the BM25, dense and hybrid retrievers that produce `chunks`; here a
small read-only BM25 stands in for them. Stage 14 improves what gets retrieved, 15 measures retrieval and
generation separately (with an LLM judge for faithfulness, the check regexes can't do), and 16 wires it all
into one assistant. In the LangGraph track, 24 (context engineering) is the same discipline of deciding
exactly what goes into the window, and 29 (agent evals) is the harness pattern stage 15 reuses.
