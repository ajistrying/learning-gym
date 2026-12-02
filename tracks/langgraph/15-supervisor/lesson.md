# Supervisor: routing between specialists

**Why this exists.** One prompt that must hint, review *and* explain does all three badly. Better:
small **specialists**, each with one focused prompt, and a **supervisor** that reads the conversation
and decides who speaks next, or that the job is done. That's the tutor's architecture.

**First principles**
- The supervisor's decision is **structured output** (stage 08) over a closed set:
  `Route(next: Literal["hint", "reviewer", "explainer", "FINISH"])`. No string parsing, no invented
  agent names.
- A node can route by returning `Command(goto=node_name, update={...})`: decision and state update
  together, no conditional-edge function needed. `goto=END` finishes.
- Specialists are the same LLM node from stage 05 with different system prompts. They tag their
  reply with `AIMessage(..., name="hint")` so everyone (and you, debugging) knows who said what.
- Every specialist reports back to the supervisor: `add_edge(name, "supervisor")`.
- A **turn budget** (stage 03, again) stops a supervisor that keeps delegating.

```
              +--------> hint --------+
START -> supervisor ---> reviewer ----+--> (back to supervisor)
              |  +-----> explainer ---+
              +--FINISH / budget--> END
```

## Your task (`exercise.py`)
`State` extends `MessagesState` with `turns: int`.

1. `make_specialist(model, name, system_prompt)`: node calling
   `model.invoke([SystemMessage(system_prompt), *messages])` and appending
   `AIMessage(reply.text, name=name)`.
2. `make_supervisor(model, max_turns)`: node that
   - returns `Command(goto=END)` if `turns` (default 0) `>= max_turns`;
   - otherwise asks `model.with_structured_output(Route)` with
     `[SystemMessage(SUPERVISOR_PROMPT), *messages]`;
   - `FINISH` -> `Command(goto=END)`; else `Command(goto=route.next, update={"turns": turns + 1})`.
3. `build_graph(model, max_turns=3)`: `supervisor` plus one node per entry of `SPECIALISTS`
   (name -> prompt), `START -> supervisor`, each specialist `-> supervisor`. Compiled.
