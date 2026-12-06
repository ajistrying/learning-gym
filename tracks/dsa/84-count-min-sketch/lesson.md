# Count-min sketch and streaming top-k

**The problem in a real system.** "What are the 10 most requested URLs in the last minute?" "Which
API keys are sending the most traffic?" "Which search queries are trending?" The stream is huge and
the set of distinct items is unbounded (every URL with a different query string is a new key). A
`Counter` of every item grows without limit. Network routers, CDN log pipelines, Twitter-style
trending, database query planners and Redis (`CMS.*`, `TOPK.*` in Redis Stack) all use fixed-memory
**sketches** instead, and accept a bounded error.

**How the count-min sketch works.** A table of `depth` rows by `width` counters, all 0, and one hash
function per row.

```
              width = 8
row 0:  [0 3 0 0 5 0 1 0]      add("/home"): row 0 col 4 += 1
row 1:  [1 0 5 0 0 3 0 0]                    row 1 col 2 += 1
row 2:  [0 0 0 4 1 0 0 4]                    row 2 col 3 += 1
estimate("/home") = min(5, 5, 4) = 4
```

- `add(x, c)`: in each row, add `c` to the counter at that row's hash of `x`.
- `estimate(x)`: the **minimum** across rows. Every counter is `x`'s count plus collisions from other
  items, so each is an over-estimate; the minimum is the least polluted. **It never underestimates.**

**The guarantee.** With `width = ceil(e / epsilon)` and `depth = ceil(ln(1 / delta))`, for any item:
`true <= estimate <= true + epsilon · N` with probability at least `1 - delta`, where `N` is the
total count added. Width controls *how big* the error is (a fraction of the whole stream, not of the
item); depth controls *how likely* you are to exceed it. For epsilon = 0.1%, delta = 1%: 2,719 x 5 =
13,595 counters, whether the stream has a thousand distinct items or a billion.

Note the error is relative to `N`, the whole stream. That makes the sketch accurate for **heavy
hitters** (big counts) and nearly useless for rare items (an error of `0.001 · N` swamps a count of 3).
That is exactly the right trade for top-k.

**Top-k on a stream.** Keep the counts in the sketch and only the `k` current leaders in a
**min-heap**, keyed by estimate. On each event:
1. Add it to the sketch, read its new estimate.
2. Already a leader: update its estimate (re-heapify; O(k), fine because `k` is small).
3. Fewer than `k` leaders: push it.
4. Otherwise, if its estimate is strictly greater than the heap's minimum, replace the minimum.

Memory: the sketch plus `k` entries. An evicted item loses nothing, because the sketch still has its
count, so it climbs back as soon as it deserves to.

| | cost |
|---|---|
| sketch `add` / `estimate` | O(depth) |
| top-k per event | O(depth + log k), or O(depth + k) with a plain re-heapify on update |
| memory | O(width · depth + k), independent of the number of distinct items |

## What an interviewer would probe
1. Why the minimum, and why does it never underestimate? What if counts can go down (a "turnstile"
   stream with deletions)? (Then the minimum is no longer safe; count-median sketches handle it.)
2. Size it: error at most 0.1% of traffic, 99% confidence. (Width 2,719, depth 5.)
3. Why a size-k min-heap rather than a max-heap or a sorted list? (Answered in the follow-up.)
4. "Top-k in the *last minute*": how do you window it? (One sketch per time bucket, e.g. per 10
   seconds; query by summing the sketches of the buckets in the window, since sketches with the same
   hashes add cell by cell, and drop the oldest bucket as time advances. Same structure as the
   sliding-window counter in the rate limiter.)
5. Across 100 servers? (Sketches with identical width, depth and hashes merge by adding tables, so
   each server sketches locally and an aggregator sums them.)

## Your task (`exercise.py`)
`CountMinSketch(width, depth)` (`ValueError` if either is < 1):
- attributes `width`, `depth`, `table` (`depth` lists of `width` ints), `total` (sum of all counts).
- `CountMinSketch.from_error(epsilon, delta)`: `width = ceil(e / epsilon)`, `depth = ceil(ln(1/delta))`.
- `add(item, count=1)` (`ValueError` on a negative count), `estimate(item) -> int`.
- Use `hashlib` for the row hashes (the built-in `hash()` is banned: it changes between processes).

`TopK(k, width=2000, depth=5)`:
- `add(item)`: feed the sketch, then maintain the size-`k` min-heap as above. A newcomer must be
  **strictly** greater than the current minimum to displace it.
- `top() -> list[(item, estimate)]`, highest estimate first, ties by item ascending.
- Apart from the sketch, a `TopK` may hold at most `k` items in any list or dict attribute (the tests
  check), so no exact counter of everything on the side.

## How this connects
- **Top-k frequent (32)** is this problem with exact counts in memory; here the counts no longer fit.
- **Binary heap (07)** and **merge k sorted (33)**: the same "keep the k best in a min-heap, compare
  against the root" move.
- **Bloom filter (83)**: same `k` hashed slots; Bloom answers "seen?", count-min answers "how many?".
- **Rate limiter (python/21)**: a sketch is how you count requests per key when there are too many
  keys to store; it can only over-count, so it may throttle a light client by mistake but never lets
  a heavy one through. Windowed sketches mirror its sliding-window counter.
- **Hash map (06)**: the exact alternative, with memory proportional to distinct keys.
