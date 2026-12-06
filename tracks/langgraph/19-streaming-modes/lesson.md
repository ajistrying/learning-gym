# Streaming: values, updates, custom, messages

**Why this exists.** An agent run takes seconds to minutes. `invoke` makes the user stare at a
spinner until the very end. Streaming lets you show *what is happening*: which step is running,
progress inside a long step, and the model's answer token by token. In LangGraph it's the same
`graph.stream(...)` call; `stream_mode` picks **which events** you get.

**First principles.** The runtime executes the graph in super-steps and already knows when each
node finishes and what it wrote. Stream modes are views onto that event feed:

| `stream_mode` | yields | use it for |
|---|---|---|
| `"values"` | the **full state** after each step | "show me the current state" UIs, debugging |
| `"updates"` (default) | `{node_name: what_it_returned}` per node | "step X finished" logs, node timelines |
| `"custom"` | whatever a node passes to its **stream writer** | progress bars, partial results |
| `"messages"` | `(message_chunk, metadata)` for each LLM token | typing-effect chat UIs |

- **Custom events**: inside a node, `writer = get_stream_writer()` (from `langgraph.config`), then
  `writer({...})` as often as you like. Also available as `runtime.stream_writer`. With no one
  streaming `"custom"`, the calls are no-ops, so emitting is free.
- **Multiple modes at once**: pass a list, `stream_mode=["custom", "values"]`, and every item
  becomes a `(mode, chunk)` tuple. That's how you show progress *and* get the final state from one run.
- **Token streaming needs no extra code in the node.** The node calls plain `model.invoke(...)`.
  LangGraph listens to the model's callbacks and turns each chunk into a `"messages"` event.
  `metadata["langgraph_node"]` says which node the model call was in. Filter on it when several
  nodes call models. (A model that can't stream gives you one chunk with the whole reply.)

```
stream_mode=["custom", "values"]:
  ("values", {docs})                              <- input
  ("custom", {"stage": "split", "done": 1, ...})  <- from inside split, while it runs
  ("custom", {"stage": "split", "done": 2, ...})
  ("values", {docs, chunks})                      <- split finished
  ("custom", {"stage": "summarize", ...})
  ("values", {docs, chunks, summary})             <- final state = last "values" item
```

**Aside.** `stream(..., version="v2")` (LangGraph >= 1.1) yields uniform dicts
`{"type": mode, "ns": ..., "data": ...}` instead of bare chunks or tuples. Same events, easier
to dispatch on. The tests here use the default v1 shapes.

## Your task (`exercise.py`)
1. `split(state)`: cut each doc into sentences (`doc.split(".")`, stripped, empties dropped), all
   docs into one `chunks` list. After **each** doc emit
   `{"stage": "split", "done": i, "total": n}` (1-based) with `get_stream_writer()`.
2. `make_summarizer(model)` -> node `summarize`: call
   `model.invoke([SystemMessage(SUMMARY_PROMPT), HumanMessage("\n".join(chunks))])`, **then** emit
   `{"stage": "summarize", "done": 1, "total": 1}`, return `{"summary": reply.text}`.
3. `build_pipeline(model)`: `START -> split -> summarize -> END`, compiled.
4. `node_order(graph, inputs)`: the node names in the order they finished, from `"updates"` mode.
5. `run_with_progress(graph, inputs, on_progress)`: stream `["custom", "values"]`, call
   `on_progress(event)` for each custom event, return the last `"values"` state.
6. `stream_tokens(graph, inputs)`: from `"messages"` mode, the `.text` of every chunk produced in
   node `"summarize"`.

## How this connects
The `"updates"` events are the same writes the checkpointer (**10**) saves. `"values"` is what
`get_state` would show at each step. The stream writer is another per-run dependency handed in by
the runtime, like context in **18**. With subgraphs (**14**) pass `subgraphs=True` to see inner
events. When a run hits an `interrupt` (**11**, **22**), the stream ends with an `__interrupt__`
update. Custom events are the observer pattern (**python/14-observer**): nodes publish, and the
caller decides who listens.
