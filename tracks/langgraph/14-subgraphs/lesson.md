# Subgraphs

**Project B: the gym's own tutor.** From here on you build the multi-agent tutor behind `gym hint`
and `gym review`. Each specialist is a small graph; the tutor composes them.

**Why this exists.** Big graphs get hard to read and test. A **subgraph** is a compiled graph used as a
node of another graph: one team can own "diagnose a failing test", test it alone, and the tutor just
plugs it in. Same idea as functions calling functions.

**Two ways to plug a child in**
1. **Shared keys**: `parent.add_node("diagnose", child_graph)`. The child reads the keys of its own
   schema from the parent state and its updates to those keys flow back. Works when the schemas
   overlap.
2. **Wrapper node**: when schemas differ, write a normal node that *translates*:

```python
def diagnose(state: TutorState) -> dict:
    out = child.invoke({"test_output": state["test_output"]})  # parent -> child
    return {"diagnosis": f"{out['error_kind']}: {out['summary']}"}  # child -> parent
```

The child's internal keys never leak into the parent.

```
child (DiagnoseState):   START -> classify -> explain -> END

parent A (shared keys):  START -> diagnose[child] -> END
parent B (wrapper):      START -> diagnose(fn: invoke child, map keys) -> END
```

`classify` is deliberately plain Python: don't spend an LLM call on what a string check can do.
`get_graph(xray=True)` draws the child's nodes inside the parent, handy for debugging.

## Your task (`exercise.py`)
1. `classify_error(test_output) -> str`, first match wins: `"SyntaxError"` -> `"syntax"`;
   `"ImportError"` or `"ModuleNotFoundError"` -> `"import"`; `"NotImplementedError"` ->
   `"not_started"`; `"AssertionError"` or `"assert "` -> `"wrong_result"`; otherwise `"other"`.
2. `build_diagnoser(model)`: child over `DiagnoseState` with nodes `classify` (sets `error_kind`) and
   `explain` (calls `model.invoke([SystemMessage(EXPLAIN_PROMPT), HumanMessage(...)])` with the kind
   and the test output; sets `summary` to the reply text). Compiled.
3. `build_tutor_shared(model)`: parent over `SharedState`, child added **directly** as node `diagnose`.
4. `build_tutor_wrapped(model)`: parent over `TutorState`, node `diagnose` is a wrapper that invokes
   the child and returns `{"diagnosis": f"{error_kind}: {summary}"}`.
