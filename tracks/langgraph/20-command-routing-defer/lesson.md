# Routing with Command, and deferred joins

**Why this exists.** Stage 03 routed with conditional edges: a node writes state, then a separate
routing function reads it and picks the next node. The decision is made twice, in two places, and
they can drift apart. Often the node that does the work already *knows* where to go next. A
`Command` lets it say so in its return value: "here's my update, and go there next".

**First principles**
- A node may return `Command(update={...}, goto="node_name")` instead of a dict. `update` goes
  through the reducers like any return value; `goto` schedules the next node (a list fans out, `END`
  finishes).
- `goto` adds to the static edges, it doesn't replace them. A node with a `Command` *and* an outgoing
  `add_edge` runs both targets. Routing nodes normally have no outgoing edges.
- **The graph can't see inside your function**, so it doesn't know where `goto` may lead. For
  validation and diagrams, tell it: annotate the return type `-> Command[Literal["a", "b"]]`, or pass
  `add_node(..., destinations=("a", "b"))`. Without either, `get_graph()` draws an edge to `END`
  and none to your real targets. Execution still works, but the diagram is wrong.
- Conditional edge or Command? Use a **conditional edge** when routing is a pure function of
  state that you want to unit-test and reuse apart from the node. Use **Command** when the decision
  comes out of the node's own work (a model's choice, a human's answer in stage 11, an error
  handler in stage 21).

**Deferred joins.** Nodes run in super-steps. A node with two incoming edges runs in the step
after *any* predecessor finishes. With branches of unequal length that means it runs **once per
branch**:

```
START -+-> lint -------------------+
       |                           +-> report   (without defer: runs in step 2 AND step 3)
       +-> scan_deps -> scan_licenses+
```

`add_node("report", report, defer=True)` delays the node until nothing else is left to run, so it
runs once and sees every finding. It's a barrier: "wait for all the branches, however long they are".

## Your task (`exercise.py`)
The handlers (`_handler(name)`), the audit nodes and `report` are given.

1. `triage(state)`: lower-case the text; any of `BILLING_WORDS` -> `"billing"`, else any of
   `TECH_WORDS` -> `"tech"`, else `"human"`. Return `Command(update={"category": c}, goto=c)`.
2. `build_triage()`: nodes `triage`, `billing`, `tech`, `human` (each via `_handler(name)`, each
   `-> END`), `START -> triage`. **No conditional edges.** The drawn graph must show
   `triage -> billing/tech/human` and not `triage -> END`.
3. `build_audit()`: `START -> lint -> report` and `START -> scan_deps -> scan_licenses -> report`,
   `report -> END`. `report` must run exactly once, after both branches.

## How this connects
Stage **03** is the conditional-edge version of the same routing. **11** (human-in-the-loop) routes
with `Command` from the human's decision, and **15** (supervisor) does it from a model's choice.
**21** has error handlers that return a `Command` to send a failed run down a recovery path. Deferred joins
are the fan-in half of **13** (map-reduce with `Send`), and they're how you make a join wait when the
branches take different numbers of steps. The design question is the strategy pattern's
(**python/13-strategy**): should the decision live with the actor or in a separate dispatcher?
