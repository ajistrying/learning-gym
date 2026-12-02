# Reflection: writer and critic

**Why this exists.** First drafts from a model are often good but not right: missing a point,
too long, unsupported claims. A cheap fix is to have a **critic** review the draft and send it back
for revision until it passes. That is a loop, and every loop needs an exit you control (stage 03).

**First principles**
- Two roles, two prompts. The **writer** turns the task (plus, on later rounds, the previous draft and
  the critique) into a draft. The **critic** either replies `APPROVED` or lists what to fix.
- The routing function reads a crisp signal from state: did the critique start with `APPROVED`?
  Natural language is fuzzy; agree on a token and check for it.
- A budget (`max_iterations`) guarantees termination and you still return the best draft so far.
- Configuration like `max_iterations` belongs in the builder, captured in a closure, not in state
  that callers could forget to pass.

```
START -> writer -> critic --route--> END   (APPROVED, or budget spent)
           ^                 |
           +---- revise -----+
```

## Your task (`exercise.py`)
State: `task: str`, `draft: str`, `critique: str`, `iterations: int`.

1. `make_writer(model)`: node calling
   `model.invoke([SystemMessage(WRITER_PROMPT), HumanMessage(prompt)])`, where `prompt` is the task,
   and on revisions (when a critique exists) also contains the previous draft and the critique.
   Returns `{"draft": reply.text, "iterations": iterations + 1}` (`iterations` defaults to 0).
2. `make_critic(model)`: `[SystemMessage(CRITIC_PROMPT), HumanMessage(...)]` with the task and the
   draft; returns `{"critique": reply.text}`.
3. `make_router(max_iterations)` returns `route(state) -> "revise" | "end"`: `"end"` if the critique,
   stripped and upper-cased, starts with `"APPROVED"`, or `iterations >= max_iterations`.
4. `build_graph(model, max_iterations=3)`: the graph above, nodes `writer` and `critic`, compiled.
5. `write(model, task, max_iterations=3) -> str`: run it and return the final draft.
