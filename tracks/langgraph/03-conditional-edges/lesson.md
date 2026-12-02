# Conditional edges and loops

**Why this exists.** Agents are loops: "call the model, maybe call a tool, go back to the model, stop
when done". A fixed pipeline can't express "maybe" or "go back". **Conditional edges** let a function
look at the state and pick the next node; pointing an edge back to an earlier node makes a **cycle**.

**First principles**
- A **routing function** is `state -> str`. It does not update state; it only picks a branch.
- `add_conditional_edges(source, router, path_map)` runs `router` after `source` finishes and maps
  its return value to a node name (or `END`). The path map also documents the possible branches
  for `get_graph()` drawings.
- The source can be `START`: route straight away based on the input.
- Loops are just edges back to a node that already ran.

```
            +---------- "step" ---------+
            v                           |
START --?--> step --?-------------------+
       |              |
       +-- "done" ----+--> END
```

**Every loop needs a way out.** Two layers protect you:
1. *Business rule*: your router returns `"done"` when the work is finished **or** a budget
   (`max_steps`) is spent. The graph ends normally with a usable state.
2. *Crash barrier*: `recursion_limit` (max super-steps per `invoke`) makes LangGraph raise
   `langgraph.errors.GraphRecursionError` if the graph never stops. Set it per call with
   `graph.invoke(inp, {"recursion_limit": 25})`. The default was 25 for years, but LangGraph 1.2
   raised it to about 10,000, so a runaway loop can burn a lot of model calls before it trips:
   set a tight limit yourself.

We use the Collatz sequence as a toy loop: if `n` is even, `n // 2`, else `3n + 1`, until `n == 1`.
Starting at 27 takes 111 steps, more than a limit of 25.

## Your task (`exercise.py`)
State: `n: int`, `steps: int`, `path: list[int]` (concatenating reducer), `max_steps: int | None`.

1. `step(state)`: compute the next Collatz value; return `{"n": nxt, "steps": steps + 1, "path": [nxt]}`.
2. `should_continue(state) -> "step" | "done"`: `"done"` when `n == 1` or when `max_steps` is set
   (not `None`) and `steps >= max_steps`; otherwise `"step"`.
3. `build_graph()`: conditional edges from `START` and from `step` using `should_continue`, with the
   path map `{"step": "step", "done": END}`.
4. `run(n, max_steps=None, recursion_limit=25)`: invoke with
   `{"n": n, "steps": 0, "path": [n], "max_steps": max_steps}` and the given `recursion_limit`;
   return the final state. Do **not** catch `GraphRecursionError`.
