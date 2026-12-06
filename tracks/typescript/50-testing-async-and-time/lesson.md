# Writing tests: async code and fake time

**Why this exists.** Retries, timeouts, caches with expiry, debounced handlers: real systems are full
of code whose behaviour depends on *time*. Tests that `await sleep(1000)` are slow, and tests that
race the real clock are flaky. The professional move is to **own the clock** in the test, then check
timing to the millisecond. This is also a favourite interview probe: "how would you test a retry with
backoff without waiting?"

**First principles**
- **Async tests**: make the test function `async` and `await` the code. A rejected promise fails the
  test. To check a failure, `await assert.rejects(promise, { message: "..." })`; a bare `try/catch`
  that forgets to assert in the `catch` passes on code that never fails.
- **Fake timers**: `mock.timers.enable({ apis: ["setTimeout", "Date"], now: 0 })` replaces
  `setTimeout` and `Date` with a frozen clock. `mock.timers.tick(ms)` moves it forward and runs, right
  away and synchronously, every timer that became due. `mock.timers.reset()` in `afterEach` restores
  real time. List the `apis` explicitly: the default fakes `setImmediate` too, which you need real (below).
- **Microtasks vs timers.** After `await fn()` rejects, the code continues in a *microtask*, and only
  then calls `setTimeout`. `tick()` doesn't run microtasks, so tick too early and there's no timer to
  fire. The `flush()` helper (`await new Promise(r => setImmediate(r))`) lets every pending promise
  callback run first. The rhythm: **start, flush, assert, tick, flush, assert**.
- **Pin timing on both sides**: assert nothing happened at `delayMs - 1`, then that it did at
  `delayMs`. The same boundary idea as TS 48, on the time axis.
- **Unhandled rejections**: if a promise rejects while nothing listens, Node reports it even if you
  attach a handler later. Create `const rejected = assert.rejects(p, ...)` *before* moving time, and
  `await rejected` at the end.
- **Spies count attempts**: `mock.fn(async () => ...)` with distinct error messages per call
  ("boom 1", "boom 2") lets you check both *how many* calls and *which* error surfaced.

## Your task (`exercise.ts`)
`impl.ts` (read-only) exports `retry(fn, { attempts, delayMs })` and `TtlCache`; the doc comments are
the spec. Fake timers and `flush()` are set up for you. Write at least 5 tests covering:
1. retry when `fn` succeeds at once, after some failures, and on the last allowed attempt;
2. exactly how long retry waits between attempts;
3. what retry does when every attempt fails: how many calls, and which error it rejects with;
4. exactly when a cache entry expires, and what setting a key again does to its expiry.

`gym check` runs your tests against `impl.ts` (must pass) and against several buggy variants (each
must make at least one of your tests fail), and names the rough area of any that survived.

## How this connects
- **TS 34 (debounce/throttle)** and **TS 36 (retry with backoff)** were graded by tests written exactly
  like these; reread their `exercise.test.ts` now that you know the moves.
- **python/71-fakes-vs-mocks**: a fake clock is just another injected double. In Python you'd inject a
  `now()` function or use freezegun; **python/72** covers asserting exceptions (`pytest.raises`), the
  sync cousin of `assert.rejects`. python/69-70 map to TS 48.
- **TS 49**: `mock.fn` here is the same spy; time is simply one more dependency you control.
