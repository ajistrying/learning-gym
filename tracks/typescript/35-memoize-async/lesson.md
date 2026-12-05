# Async memoize with TTL and request deduplication

`memoize` caches a function's result by its arguments. For an **async** function there are two
twists that interviewers look for:

1. **Cache the promise, not the value.** If two components ask for user `u1` at the same time, the
   naive version (check cache, `await fn()`, store value) fires two requests: neither has a value to
   find yet. Store the *promise* the moment you call `fn`, and the second caller gets the same
   in-flight promise. That's **request deduplication** (also called coalescing or single-flight).
2. **Don't cache failures.** A rejected promise stuck in the cache means every caller gets the same
   error until it expires. Concurrent callers share the failure (they asked during the same attempt),
   but the entry is removed so the *next* call retries.

**TTL (time to live).** An entry is fresh for `ttlMs` **after its value arrived**. While in flight it
never expires (expiry is `Infinity`), so a slow request is never fired twice. Expiry is a comparison:
`clock.now() < entry.expiresAt`.

**Inject the clock.** `Date.now()` inside the function makes "does it expire after 500ms?" a test
that sleeps. A `Clock` with `now(): number`, defaulting to the system clock, lets the test set time
to exactly 499 and 500.

**The key.** Default `JSON.stringify(args)`; let callers pass `key(...args)` when arguments include
noise (a trace id) or aren't serializable.

## Your task

In `exercise.ts`, implement
`memoizeAsync<A extends unknown[], T>(fn: (...args: A) => Promise<T>, options: MemoOptions<A>): Memoized<A, T>`
where `MemoOptions<A> = { ttlMs: number; clock?: Clock; key?: (...args: A) => string }` and
`Memoized<A, T>` is the wrapped function plus `clear(): void`.

- Same key and fresh (`now < resolvedAt + ttlMs`): return the cached promise; `fn` isn't called.
- Same key while in flight: return the same promise, however much time has passed.
- On rejection: every caller of that attempt rejects; the next call calls `fn` again.
- `clock` defaults to `Date.now()`, `key` to `JSON.stringify` of the arguments.

## How this connects

- **python/08-decorators**: `functools.lru_cache` is the sync version. It has no TTL, and on a
  coroutine function it caches the coroutine object, which can only be awaited once. The same
  "cache the future" idea applies in asyncio.
- **TS 19 (inventory service)**: the same injected `Clock` port, as a one-method interface.
- **TS 15**: a promise starts when created, which is exactly why caching it dedupes the request.
