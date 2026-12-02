# State, nodes and edges

**Why this exists.** An agent is a loop of "look at what we know, decide, act, update what we know".
Written as plain Python that loop turns into a tangle of `while` and `if`. LangGraph makes the loop
explicit: a **graph** of small functions that read and update one shared **state**. Once the control
flow is data, the runtime can pause it, checkpoint it, replay it, stream it and run branches in parallel.

**First principles**
- **State** is a `TypedDict`: the schema of everything the graph knows. Every node sees all of it.
- A **node** is a plain function `state -> dict`. The dict is a **partial update**: only the keys
  you return change; the rest stay as they were. Nodes never mutate `state` in place.
- An **edge** says "after node A, run node B". `START` and `END` are the virtual entry and exit.
- `builder.compile()` validates the wiring (no orphan nodes, no edges to unknown nodes) and returns a
  runnable with `.invoke(input)`, `.stream(input)`, etc. `invoke` returns the final state.

```python
builder = StateGraph(State)
builder.add_node("normalize", normalize)   # name -> function
builder.add_edge(START, "normalize")
builder.add_edge("normalize", END)
graph = builder.compile()
graph.invoke({"text": " Hi "})             # -> {"text": "hi", ...}
```

A pipeline is the simplest graph:

```
START -> normalize -> tokenize -> count -> END
```

Each node is a pure function you can unit-test without the graph. The graph only decides the order.

**Gotcha.** The input to `invoke` does not have to contain every key; missing keys simply don't exist
yet. Read only keys that an earlier node is guaranteed to have written.

## Your task (`exercise.py`)
`State` has `text: str`, `words: list[str]`, `count: int`.

1. `normalize(state)` returns `{"text": ...}` with the text stripped, lower-cased, and runs of
   whitespace collapsed to one space (`"  Hello   World "` -> `"hello world"`).
2. `tokenize(state)` returns `{"words": ...}`: the normalized text split on spaces (empty text -> `[]`).
3. `count(state)` returns `{"count": ...}`: the number of words.
4. `build_graph()` wires `START -> normalize -> tokenize -> count -> END` and returns the **compiled**
   graph. Use exactly those node names.

Each node must return only the key it owns.
