# Human in the loop: approve tool calls

**Why this exists.** Some actions should not happen without a person saying yes: sending an email,
spending money, running an expensive search. The agent should **pause** right before acting, show
what it wants to do, and continue with the human's decision, maybe minutes later, maybe in another
process.

**First principles**
- `interrupt(payload)` inside a node pauses the run. `invoke` returns the state so far plus
  `result["__interrupt__"]`, a list whose items have `.value == payload`. Requires a checkpointer.
- Resume with `graph.invoke(Command(resume=decision), config)` on the same thread. The interrupted
  node **re-runs from its first line**, and this time `interrupt(...)` returns `decision`.
  Keep side effects *after* the interrupt, or make them idempotent.
- A node can return `Command(goto="node", update={...})` to choose the next node *and* update state
  in one go: routing decided by data the human gave you.

Decisions for a proposed tool call:
- **approve**: go to `tools`, unchanged.
- **edit**: replace the AIMessage (same `id`, so `add_messages` replaces it) with corrected `args`,
  then go to `tools`.
- **reject**: answer each call with a `ToolMessage` saying it was rejected, and go back to `agent`.
  Every tool call still gets a result (stage 07's contract).

```
START -> agent --(tool calls)--> review --approve/edit--> tools -> agent
           |                       |
           +--(no calls)--> END    +--reject--> agent
```

## Your task (`exercise.py`)
1. `review(state)`: let `ai` be the last message. Call
   `interrupt({"tool_calls": ai.tool_calls})` and get `decision` (a dict with `"action"`, and
   `"args"` for edit or `"reason"` for reject). Return a `Command`:
   - `approve` -> `Command(goto="tools")`
   - `edit` -> `goto="tools"` with an update replacing `ai` by an `AIMessage` with the same `content`
     and `id`, where the **first** tool call's `args` become `decision["args"]`
   - `reject` -> `goto="agent"` with one `ToolMessage(f"Rejected by human: {reason}",
     tool_call_id=..., name=..., status="error")` per call.
2. `build_agent(model, checkpointer)`: nodes `agent` (given), `review`, `tools` (`ToolNode`);
   `START -> agent`, conditional `agent -> {"review", END}` via `tools_condition`'s logic,
   `tools -> agent`. Compile with the checkpointer.
