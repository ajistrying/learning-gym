# Observability and cost control

**The problem.** An agent decides at run time how many model calls to make. One user question costs
$0.002, the next one loops through 40 searches and costs $1.80, and you find out from the invoice.
Production agents need three things a demo doesn't: **accounting** (where did the tokens, dollars and
seconds go, per node), **limits** (a run budget that stops gracefully instead of crashing or looping),
and **telemetry** (events your dashboards and alerts can consume while the run happens).

```
START -> agent --tool calls--> tools --within budget--> agent
           |                     +--budget exhausted--> finish (partial answer) -> END
           +--final answer--> END

every node: measure (clock, usage_metadata) -> state["usage"][node] via reducer -> custom stream event
```

## Design choices

| Question | Options | Choice here, and why |
|---|---|---|
| Where to keep the numbers | Logs only / tracing backend / **graph state** | State (via a reducer): routing can *read* it to enforce budgets, and it's checkpointed with the run. Ship it to a tracer too in production. |
| Granularity | Per run / **per node** / per call | Per node: tells you *which* step is expensive. Per call lives in the stream events. |
| Token source | Estimate from text / **provider-reported `usage_metadata`** / pre-count API | Reported usage is what you're billed for. Pre-counting (token-counting endpoint) is for *predicting* a call before making it. |
| When to check the budget | Before each model call / after / inside the model client | Before the next model call (on the edge after tools): cheap and clean, but can overshoot by one call. Bound it strictly by estimating the next call's cost first. |
| What happens at the limit | Raise / hard stop / **graceful stop** | Graceful: return a labelled partial answer from what was found. The user gets something; the trace says why it stopped. |
| Telemetry transport | Print / logging / **`get_stream_writer()` custom events** | Custom stream events reach the caller (UI, gateway, metrics) live, with no global logger, and are a no-op when nobody streams. |

**Why a reducer.** Every node returns only *its own* numbers, `{"usage": {"agent": {...}}}`; the
reducer `merge_usage` sums them into the run total per node. Nodes don't read-modify-write a shared
counter, so it stays correct with parallel branches (`Send`, stage 13) where two nodes write in the
same step.

**Why inject the clock.** Latency code that calls `time.time()` directly can't be tested exactly. Pass
`clock` in (default `time.perf_counter`, monotonic, unlike `time.time`) and tests can advance a fake.

**Cost.** `usage_metadata` gives `input_tokens` and `output_tokens`; cost is
`(in * price_in + out * price_out) / 1e6` with prices in USD per million tokens. Real pricing has more
terms (cache reads/writes, batch discounts, different models per node), which is why cost belongs in
one function you can update.

## When NOT to do this
- A single-call workflow with a fixed shape: per-run cost is predictable; a dashboard is enough.
- Don't put raw prompts and outputs into the telemetry stream by default: PII and volume. Emit
  numbers and ids; keep content in an access-controlled tracer.
- Don't make the budget the only loop guard: keep `recursion_limit` as the backstop.

## Failure modes
- Missing `usage_metadata` (some providers or streaming modes omit it) counted as zero: budgets never
  fire. Treat missing usage as an alert, or estimate.
- Budget checked only on success paths: retries (stage 27) also cost tokens.
- Per-run budgets without per-user/tenant budgets: one user runs 10,000 cheap runs.
- Stopping without a useful partial answer: the spend is wasted and the user retries, spending again.
- Telemetry that blocks or raises inside a node, turning a metrics outage into an agent outage.

## What an interviewer would probe
1. How would you find out which step of your agent is the most expensive, and what would you change?
2. Where do you enforce a budget, and how much can you overshoot? How would you make it strict?
3. What happens for the user when the budget runs out mid-task?
4. Which numbers do you put on the dashboard and alert on for an agent in production?
5. How do you attribute cost per tenant/user/feature, and keep PII out of telemetry?

## Your task (`exercise.py`)
`Budget`, `PRICES`, `SYSTEM_PROMPT` and `State` (with `usage: Annotated[dict, merge_usage]` and
`stopped: str`) are given.
1. `merge_usage(left, right)`: sum stats per node and key; new nodes/keys allowed; don't mutate inputs.
2. `cost_of(usage_metadata, prices=PRICES)`: USD; missing keys count as 0.
3. `over_budget(usage, budget)`: `"steps"` if agent calls `>= max_steps`, else `"tokens"` if input+output
   `>= max_tokens`, else `"cost"` if cost `>= max_cost`, else `None` (unset limits are ignored).
   (`totals(usage)` is a suggested helper.)
4. `summarize_run(state)`: `{"total_tokens", "cost", "steps", "latency_by_node": {node: seconds},
   "stopped": state.get("stopped")}`.
5. `build_graph(model, tools, *, budget=Budget(), prices=PRICES, clock=time.perf_counter)`, compiled:
   - `agent`: time the bound model call with `clock`; return the reply and
     `{"usage": {"agent": {"calls": 1, "input_tokens", "output_tokens", "cost", "seconds"}}}`; emit
     `{"event": "llm_call", "node": "agent", **those stats}` with `get_stream_writer()`.
   - `tools`: run `ToolNode(tools)` on the state, timed; usage `{"tools": {"calls": 1, "seconds"}}`;
     emit `{"event": "tool_call", "node": "tools", "tools": [tool names], **stats}`.
   - `finish`: emit `{"event": "budget_stop", "reason": ...}`; append an `AIMessage` starting with
     `f"[stopped: {reason}"` that includes every ToolMessage's content (the partial findings); set `stopped`.
   - Edges: `START -> agent`; agent -> `tools` if tool calls else `END`; tools -> `finish` if
     `over_budget` else `agent`; `finish -> END`.

## How this connects
Stage 19 introduced `stream_mode="custom"`; here it becomes a telemetry channel. Stage 02's reducers
do the accounting. Stage 27's timeouts bound *time* per node; this stage bounds *money and steps* per
run. Stage 29's offline evals tell you a version is good; these per-run numbers tell you it stays
affordable in production.
