# Design interview: rate limiter

## The prompt
> "Our public API is getting hammered. Build a rate limiter we can put in front of it: each API key
> gets a limit. We might want different algorithms later. You have 45 minutes."

## Clarify first
A strong candidate asks before typing:
- *Limit per what?* Per key (API key, user id, IP). Keys are fully independent.
- *Which algorithm?* Two, behind one interface, so the caller can swap them.
- *What happens to a rejected request?* It's refused and **does not count** against the limit.
- *Where does time come from?* An injected clock, so tests are deterministic. No `sleep`.
- *Single process or distributed?* Single process, in memory, for now.

## Design sketch
```
            allow(key) -> bool
caller ───► RateLimiter (Protocol)
               ├── TokenBucket       per key: (tokens, last_seen)      O(1) memory
               └── SlidingWindowLog  per key: deque of allowed times   O(limit) memory
                       ▲
                    clock() -> float seconds (injected)
```
- **Token bucket**: each key has a bucket of `capacity` tokens. Tokens refill continuously at
  `refill_rate` per second, never above `capacity`. A request takes one token. You don't need a
  background timer: refill *lazily* on each call from the time elapsed since the last call.
- **Sliding-window log**: keep the timestamps of allowed requests. Drop those that fell out of the
  window, then allow if fewer than `limit` remain. A `collections.deque` makes the pruning cheap.
- The **Protocol** is the seam: the API layer depends on `RateLimiter`, not on a concrete algorithm.

## Your task (`exercise.py`)
1. `RateLimiter`: a `typing.Protocol` with `allow(self, key: str) -> bool`. Both classes below
   satisfy it structurally (no inheritance needed).
2. `TokenBucket(capacity: int, refill_rate: float, clock: Callable[[], float] = time.monotonic)`
   - A key seen for the first time starts with a **full** bucket (`capacity` tokens).
   - Tokens accrue at `refill_rate` per second of clock time, capped at `capacity`. Fractions
     count: with `refill_rate=0.5`, one token is back after exactly 2 seconds, not before.
   - `allow` returns `True` and consumes one token if at least one whole token is available;
     otherwise it returns `False` and consumes nothing.
3. `SlidingWindowLog(limit: int, window: float, clock: Callable[[], float] = time.monotonic)`
   - A request at time `now` is allowed if fewer than `limit` requests for that key were
     **allowed** in the half-open interval `(now - window, now]`. So a request allowed at `t`
     stops counting at exactly `t + window`.
   - Allowed requests are recorded; rejected ones are not.
4. Both constructors raise `ValueError` if `capacity`/`limit` is less than 1 or
   `refill_rate`/`window` is not positive. Both take the clock as the keyword `clock`.
5. Keys never affect each other.

## Follow-ups an interviewer asks
- **"We run 20 API servers."** Move state to Redis and make check-and-decrement atomic with a Lua
  script (or `INCR` + `EXPIRE` for fixed windows). Discuss clock skew: use the Redis server's time.
- **Thread safety.** Two threads reading the same bucket can both spend the last token. Use a lock
  per key (or one lock, measured first).
- **Memory.** Keys that stop calling leak state. Evict idle keys (an LRU or a TTL sweep); a full
  bucket and an empty log are both equivalent to "never seen".
- **What do clients see?** HTTP 429 with `Retry-After`; the bucket can compute exactly when the
  next token arrives.
