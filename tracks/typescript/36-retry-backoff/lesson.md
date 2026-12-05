# Retry with backoff, jitter, cancellation and timeout

Networks fail transiently: a 503, a dropped connection, a slow replica. `retry(fn)` calls `fn` again
after a failure. Doing it **well** is the interview question:

- **Exponential backoff.** Wait `base`, `2*base`, `4*base`, ... before retries 1, 2, 3, capped at
  `maxMs`. Retrying instantly in a loop hammers a service that is already struggling.
- **Jitter.** If 1,000 clients fail at the same moment, plain backoff makes them all retry at the same
  moment too ("thundering herd"). Randomize each delay. "Full jitter" picks uniformly in `[0, delay)`.
  Randomness is a dependency: inject it as `jitter(delayMs)` so tests can pass `d => d`.
- **Not everything is retryable.** A 400 or a validation error will fail the same way again.
  `shouldRetry(error, attempt)` lets the caller decide.
- **Cancellation with `AbortSignal`.** The web-standard way to say "stop": an `AbortController` owns
  it and calls `controller.abort(reason)`; anyone holding `controller.signal` can check
  `signal.aborted`, call `signal.throwIfAborted()`, or listen for `"abort"`. Aborting must stop the
  backoff wait and the attempt in progress, and the retry rejects with `signal.reason`.
- **Timeout per attempt.** Race the attempt against a timer. When the timer wins, the attempt failed
  with a `TimeoutError` (retryable like any other error), and `fn` should be told to stop.

**One signal per attempt.** `AbortSignal.any([outer, finished.signal])` aborts when the caller aborts
*or* when you abort `finished` because the attempt is over. Pass it to `fn` (so `fetch(url, { signal })`
gets cancelled) and to the timeout's sleep (so its timer is cleared when the attempt wins).

**Promise.race** settles with the first of its inputs to settle; the others keep running, which is why
you must cancel them yourself.

**Time is injected.** Every wait goes through `sleep(ms, signal)`. The tests pass a fake that records
the delays and resolves when told to, so nothing ever really waits. `defaultSleep` is the real one,
built on `setTimeout`.

## Your task

In `exercise.ts` (`TimeoutError`, `Sleep` and `RetryOptions` are given):

1. `backoffDelay(retry, baseMs, maxMs = Infinity)`: `min(maxMs, baseMs * 2^(retry-1))`, `retry` 1-based.
2. `defaultSleep(ms, signal)`: resolves after `ms` via `setTimeout`; rejects with `signal.reason` if the
   signal is already aborted or aborts while waiting (and clears the timer).
3. `retry(fn, options)`: calls `fn(attempt, signal)` with `attempt` from 1. Up to `retries` extra
   attempts; before retry *n* waits `jitter(backoffDelay(n, baseMs, maxMs))` via `sleep`. Rejects with
   the last error when out of retries or `shouldRetry` returns false. Defaults: `jitter = d => Math.random() * d`,
   `sleep = defaultSleep`, `shouldRetry = () => true`. With `timeoutMs`, each attempt that takes longer
   (measured with `sleep`) fails with `TimeoutError`. When `signal` aborts (before, during an attempt,
   or during a wait), reject with `signal.reason` right away and make no further attempts; the attempt's
   own signal must abort when it ends for any reason. `retries` must be an integer >= 0 (`RangeError`).

## How this connects

- **python/33-async-bounded-concurrency**: asyncio's `asyncio.timeout()` / `wait_for` and task
  cancellation are the Python counterparts of the timeout race and `AbortSignal`.
- **TS 19 (inventory service)**: injecting `sleep` and `jitter` is the same move as injecting a `Clock`
  and `IdGenerator`: anything non-deterministic becomes a parameter.
- **TS 34 / 37**: the same `setTimeout` + cleanup discipline, and the same "no real waiting" tests.
