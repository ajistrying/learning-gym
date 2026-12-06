# Reliability and graceful degradation

**The problem.** In production every dependency of an agent fails sometimes: the model API returns
429 or 529 (overloaded), a search tool hangs, a worker is killed mid-run during a deploy. A demo
agent turns each of those into a stack trace. A production agent decides, per failure, between
**retry**, **switch**, **degrade** and **resume**, and never does a side effect twice.

## The four moves

| Failure | Move | Mechanism here | Cost / risk |
|---|---|---|---|
| Transient (429, 529, 5xx, reset, timeout) | **Retry** with backoff | `RetryPolicy(retry_on=is_transient)` on the node | Latency; retry storms if everyone retries at once (use jitter + caps) |
| Primary model unavailable | **Switch** to a fallback model | `primary.with_fallbacks([fallback])` | Different model = different quality, prompt quirks, tool-call format; must be evaluated too |
| Tool down after retries, or a permanent error | **Degrade**: answer with less, say so | `error_handler=` routes to `answer` with `degraded=True` | Lower-quality answer; must be labelled, never silently passed off as grounded |
| Process dies mid-run | **Resume** from the last checkpoint | checkpointer + `ainvoke(None, config)` | Nodes that crashed re-run: their side effects must be idempotent |

**Retry only what can succeed next time.** A `ValueError("malformed query")` fails identically on
attempt 2 and 3; retrying it triples latency and load for nothing. Classify errors explicitly:
`TransientError`, `ConnectionError`, `TimeoutError` and LangGraph's `NodeTimeoutError` retry;
everything else goes straight to the handler. (LangGraph's default `retry_on` already refuses
`ValueError`, `TypeError`, `OSError`... but a custom predicate makes the policy visible and testable.)

**Timeouts turn hangs into errors.** `add_node(..., timeout=seconds)` caps each attempt; the timeout
raises `NodeTimeoutError`, which the retry policy sees like any other error. Timeouts work only on
**async** nodes (a sync node cannot be cancelled in-process; LangGraph refuses the combination), so
this graph's tool node is `async def` and the graph runs with `ainvoke`.

**Degrade honestly.** `add_node(..., error_handler=handler)` runs `handler(state, error: NodeError)`
after retries are exhausted (or at once for a non-retryable error). Returning
`Command(update=..., goto="answer")` continues the run on a different path. Note: a handler that
returns an update **without** `goto` ends the run there; the failed node's own edges are not taken.

**Resume, don't restart.** With a checkpointer, every completed node is saved. If the process dies in
`deliver`, `graph.ainvoke(None, config)` on the same `thread_id` continues at `deliver`: `retrieve`
and `answer` (and their tokens) are not paid for again. But `deliver` itself re-runs from its first
line, so if the provider committed before the crash, a naive re-run sends twice. The fix is an
**idempotency key derived from durable state** (`f"deliver:{request_id}"`), which the provider uses
to deduplicate. A key generated inside the node (`uuid4()`) would differ on the re-run and protect
nothing.

## When NOT to do this
- Don't add a fallback model you have never evaluated: a silent switch to a weaker model is a
  quality incident nobody notices. Log which model answered.
- Don't degrade when a wrong answer is worse than no answer (payments, medical, legal): fail
  closed and tell the user to try later.
- Don't retry non-idempotent side effects without a key; if the provider has no idempotency support,
  move the effect out of the retried node (an outbox table, or a worker that dedups by task id).
- Don't stack retries at every layer (SDK retries x node retries x client retries = 27 calls).

## Failure modes to recognise
- Retry storm: thousands of runs retry in lock-step after an outage. Exponential backoff + jitter.
- Degraded answers that look normal: users and evals can't tell grounded from ungrounded.
- Fallback hides a permanent problem (expired API key on the primary): alert on fallback rate.
- "Lost acknowledgement": the provider committed but you never heard back. Treat as unknown,
  re-send with the same key or query status; never assume it didn't happen.

## What an interviewer would probe
1. Which errors do you retry, how many times, with what backoff, and where in the stack?
2. How do you make "send the email" safe if the worker can die at any line?
3. Your fallback model is weaker. How would you know it's answering 30% of traffic?
4. What is the user experience when search is down: error, wait, or degraded answer? Who decides?
5. What does the checkpointer give you, and what does it NOT give you, after a crash?

## Your task (`exercise.py`)
1. `is_transient(exc)`: `True` for `TransientError`, `NodeTimeoutError`, `ConnectionError`,
   `TimeoutError`; `False` otherwise (e.g. `ValueError`, `PermissionError`).
2. `with_fallback(primary, fallback)`: a runnable that tries `primary`, then `fallback` on error.
3. `degrade(state, error: NodeError)`: return `Command(update={"docs": [], "degraded": True}, goto="answer")`.
4. `build_graph(primary, fallback, search, provider, *, checkpointer=None, tool_timeout=1.0, max_attempts=3)`,
   `START -> retrieve -> answer -> deliver -> END`, compiled with `checkpointer`:
   - `retrieve` (**async**): `{"docs": await search(question), "degraded": False}`; added with
     `timeout=tool_timeout`, `retry_policy=RetryPolicy(max_attempts=max_attempts, initial_interval=0.01,
     jitter=False, retry_on=is_transient)` and `error_handler=degrade`.
   - `answer`: uses `with_fallback(primary, fallback)` built once. Normal:
     `[SystemMessage(ANSWER_PROMPT), HumanMessage(question + the docs joined)]`, answer = `reply.text`.
     Degraded: `[SystemMessage(DEGRADED_PROMPT), HumanMessage(question)]`, answer =
     `DEGRADED_NOTE + reply.text`.
   - `deliver`: `provider.send(answer, idempotency_key=f"deliver:{request_id}")`, returns `{}`.

Tests run the graph with `asyncio.run(graph.ainvoke(...))`, inject failing fakes, and simulate a
worker crash right after the provider commits.

## How this connects
Stages 21 (node reliability) and 22 (durable execution) cover the mechanics; this stage is about
choosing between them per failure. Stage 10's checkpointer is what makes resume possible, and stage 11 already warned that a node re-runs
from its first line. Stage 28 adds the other half of production safety: deciding which actions may run
at all. Stage 30's budgets are the cost-side sibling of this stage's timeouts.
