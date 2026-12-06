# Node reliability: retries, timeouts, error handlers, caching

**Why this exists.** Every agent node that matters talks to something that fails: model APIs
return 529s, search endpoints hang, networks drop. If you wrap each call in your own
`try/except/sleep` loop, the policy ends up scattered and invisible, and it fights the runtime
(a hand-rolled retry inside a node can't tell a timeout from a crash). LangGraph makes failure
handling a property of the node, declared once in `add_node`, applied by the runtime.

**First principles.** For each node *attempt*, in this order:

```
attempt --raises (or exceeds timeout)--> retry_on(exc)? --yes, attempts left--> sleep(backoff) -> attempt again
                                              |
                                              +--no, or attempts exhausted--> error_handler(state, error)
                                                                                    (or the run fails)
```

- **`retry_policy=RetryPolicy(...)`**: `max_attempts` (counts the first try), `initial_interval`,
  `backoff_factor`, `max_interval`, `jitter`, `retry_on` (exception types or a predicate).
  The **default** `retry_on` retries most things but *not* `ValueError`, `TypeError`, `KeyError`,
  `RuntimeError`, `OSError` (which includes the built-in `TimeoutError`)...: bugs don't
  fix themselves on retry. A retry re-runs the **whole node** from its first line, and writes from
  the failed attempt are thrown away.
- **`jitter=True` (the default) adds `random.uniform(0, 1)` seconds to every wait.** Good against
  thundering herds in production; in tests it makes three retries take up to 3 s. Turn it off there.
- **`timeout=`** (seconds, `timedelta` or `TimeoutPolicy(run_timeout=, idle_timeout=)`) caps **each
  attempt** and raises `NodeTimeoutError`, which the retry policy can retry. It works only for
  **async** nodes, because only coroutines can be cancelled safely. A sync node with a timeout fails at
  `compile()`. So the graph runs with `ainvoke`.
- **`error_handler=fn`** runs once retries are exhausted (or right away for non-retryable errors).
  It's called like a node, with the failure injected through a parameter that must be named
  `error` and typed `NodeError` (`.node`, `.error`). **The failed node's outgoing edges do not fire**:
  if the handler returns a plain dict the run just ends after it. Return `Command(update=..., goto=...)`
  to continue down a recovery path. `interrupt()` is never routed to the handler.
- **`cache_policy=CachePolicy(key_func=..., ttl=...)`** + `compile(cache=InMemoryCache())`: skip a
  node when its key was seen before and reuse its writes. The default key hashes the node's whole
  input. A custom `key_func(state)` decides what "the same work" means. Without `cache=` at compile
  time the policy silently does nothing.

## Your task (`exercise.py`)
`fetch` (async, calls the injected `fetcher`) and `summarize` (calls the injected `summarizer`)
are given.

1. `FETCH_RETRY`: a `RetryPolicy` with `max_attempts=3`, `initial_interval=0.01`, `jitter=False`, and
   `retry_on=(ConnectionError, NodeTimeoutError)`.
2. `fetch_failed(state, error: NodeError)`: return
   `Command(update={"raw": "", "error": f"{error.node}: {type(error.error).__name__}"}, goto="summarize")`.
3. `build_graph(fetcher, summarizer)`:
   - `"fetch"` with `retry_policy=FETCH_RETRY`, `timeout=FETCH_TIMEOUT`, `error_handler=fetch_failed`;
   - `"summarize"` with a `CachePolicy` keyed on `state["raw"]` (two queries that fetch the same
     page should summarize once);
   - `START -> fetch -> summarize -> END`, compiled with `cache=InMemoryCache()`.

The tests drive it with `asyncio.run(graph.ainvoke(...))` and fake fetchers that fail, raise a bug,
or hang.

## How this connects
The flaky fakes are stage **05**'s dependency injection again: you can't test failure policies
against a real API. `runtime.execution_info.node_attempt` (the `Runtime` from **18**) tells a node
which attempt it's on, for example to switch to a fallback model on attempt 2. Retries re-run a node
from the top, the same re-execution as resuming after `interrupt()` (**11**) or a crash (**22**),
so side effects inside retried nodes need idempotency (**22**). The handler's `Command` routing is
stage **20**. Compare with the python track's rate limiter (**python/21**) and decorator-based
retries (**python/08-decorators**): here the policy is configuration on the graph, not code wrapped
around the call.
