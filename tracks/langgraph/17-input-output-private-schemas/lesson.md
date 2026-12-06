# Input, output and private schemas

**Why this exists.** In stages 01-04 the state was one `TypedDict`, so callers had to know (and could
write) every internal key, and `invoke` returned all of them. A real graph is a component with a
contract: callers send a question and get an answer. The scratch work in between is an
implementation detail, and changing it shouldn't break callers. LangGraph lets the public
*input*, the public *output* and the internal *working state* have different schemas.

**First principles**
- Under the hood the state is a set of **channels**, one per key. `StateGraph` collects channels from
  every schema it's shown: the state schema, `input_schema=`, `output_schema=`, and each node's
  **input annotation** (`def node(state: Something)`).
- `StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)`:
  - `invoke` only accepts keys from `InputState`; other keys are **silently dropped**.
  - `invoke` returns only the keys of `OutputState`.
  - Internally, nodes still read and write any channel.
- A node sees only the keys of the type it annotates its `state` with. Annotate with `InputState`
  and you see only `question`.
- A **private channel** is a key that isn't in `OverallState` at all. It exists because some node
  declares a schema containing it as its *input*. One node writes it, another reads it, and neither
  the caller nor the output ever sees it.

```
caller --{question}--> normalize --{normalized}--> extract --{keywords}--> compose --> {answer, keyword_count}
         InputState      (internal)                (private)               reads PrivateState   OutputState
```

**Gotcha.** Writing a key that no schema declares is not an error. The write is simply dropped, and
the next node finds nothing there. The *return* annotation doesn't count: `def extract(...) -> PrivateState`
alone doesn't create the channel. A node has to read it through its input annotation (or
`add_node(..., input_schema=PrivateState)`).

**Gotcha 2.** `output_schema` filters what `invoke` returns. `stream(stream_mode="values")` still
shows the whole internal state. "Private" means "out of the public contract", not "secret".

## Your task (`exercise.py`)
The four schemas are given. Use exactly these node names.

1. `normalize(state: InputState)` returns `{"normalized": ...}`: lower-cased, `?` removed, whitespace
   collapsed (`"  What is   LangGraph? "` -> `"what is langgraph"`).
2. `extract(state: OverallState)` returns `{"keywords": [...]}`: the words of `normalized` that are
   not in `STOPWORDS`, in order.
3. `compose(state: PrivateState)` (the annotation matters: the tests check it) returns
   `{"answer": "You asked about: <keywords joined by ', '>", "keyword_count": <how many>}`.
4. `build_graph()`: `StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)`,
   `START -> normalize -> extract -> compose -> END`, compiled.

## How this connects
This is encapsulation, like a function signature that hides its locals, or a public API over
private fields. It matters most in **14-subgraphs**, where a subgraph's input/output schema is
the interface the parent graph sees. Private channels are how map-reduce workers (**13**) and
planners (**08/09**) keep scratch data out of the final answer. Same idea as the python track's
ports and adapters (**python/31**): a narrow contract at the boundary, freedom inside.
