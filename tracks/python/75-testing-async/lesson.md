# Writing tests: testing async code

**Why this exists.** Async code fails in ways synchronous code can't: two things run at once when
only one should, nothing runs at once when it should, a timeout leaves a task running in the
background, an error is swallowed by a task nobody awaited. These bugs hide from tests whose fakes
return instantly, because an instant fake never lets anything overlap.

**First principles**
- **Running async tests.** A test must run inside an event loop. Two options:
  - `asyncio.run(coro)` inside a plain `def` test. Zero plugins, fine for a one-off;
  - a plugin that runs `async def` tests for you. anyio's plugin is installed here: mark a test
    (or the module, `pytestmark = pytest.mark.anyio`) and write `async def test_...` with `await`.
    It uses the asyncio backend by default; pytest-asyncio (`@pytest.mark.asyncio`) is the other
    common plugin, same idea.
- **Fakes must actually await.** `async def fetch(url): return "x"` completes without ever yielding
  to the event loop, so concurrency, ordering and timeouts are never exercised. `await asyncio.sleep(d)`
  makes the fake take time, and different delays make calls finish in a different order than they
  started.
- **Instrument the fake.** Count calls in flight (`+1` on entry, `-1` in `finally`) and keep the
  maximum; record which calls finished and which got `asyncio.CancelledError` (catch it, record,
  re-raise). Then concurrency and cancellation become plain asserts.
- **Assert the exact number.** `max_in_flight <= limit` passes for code that runs everything
  one at a time. `== limit` checks both "never more than" and "really concurrent".
- **Timing without flakiness.** Don't assert on wall-clock durations ("took < 0.2s"); CI machines
  stall. Assert on outcomes: results, order, what got cancelled. Keep sleeps short but well apart
  (0.01 vs 0.5), so the ordering is decided by the timers, not by luck.
- **Errors and cleanup.** `pytest.raises` works around `await`. After the error, check that nothing
  is left running: a leaked task keeps using resources and can fail later in some unrelated test.

## Your task (`exercise.py`)
`impl.py` (read-only) has `fetch_all(urls, fetch, *, limit=3, timeout=1.0)`. The docstring is the
spec. Write at least 5 tests covering:
1. results come back in input order, even when calls finish in a different order;
2. the concurrency limit, from both sides;
3. the per-fetch timeout: the slow one becomes None, the fast one is unaffected, and what happens to
   the slow call itself;
4. a failing fetch: the error reaches the caller, and what happens to the calls still in flight;
5. edge inputs: an empty list, an invalid limit.

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived.

## How this connects
- **71-fakes-vs-mocks**: the same "record and assert" fake, now with time and concurrency in it.
- **74-patching-and-isolation**: here the dependency is injected (`fetch`), so no patching needed.
- **72-exceptions-and-properties**: `pytest.raises(..., match=...)` again, now around an `await`.
