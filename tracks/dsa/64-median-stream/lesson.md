# Median of a data stream

**The problem.** Numbers arrive one by one (latencies, prices, sensor readings). After each one you
must report the median so far. Re-sorting each time is O(n log n) per query; keeping a sorted list
and inserting is O(n) per add (shifting elements). Over n adds both are O(n^2)-ish. Two heaps give
**O(log n) per add and O(1) per median.**

**First principles.** The median only cares about the *boundary* between the lower half and the
upper half of the sorted order. You don't need either half sorted, you only need:

- the **largest** value of the lower half, and
- the **smallest** value of the upper half.

"Largest of a set, with inserts" is a max-heap; "smallest of a set, with inserts" is a min-heap.

```
low  (max-heap)   |   high (min-heap)
  1 2 3   top=3   |   top=7   7 9
```

**Invariants** (say them out loud in an interview):

1. **Order:** every value in `low` <= every value in `high`.
2. **Size:** `len(low) == len(high)` or `len(low) == len(high) + 1`.

Then the median is `low`'s top when the sizes differ, otherwise the mean of the two tops.

**The add dance (3 steps, always correct).**

1. Push `x` onto `low`.
2. Pop `low`'s top and push it onto `high`. Whatever `x` was, the largest of `low` now moved across,
   so invariant 1 holds.
3. If `high` is now bigger than `low`, move `high`'s top back to `low`. Invariant 2 holds.

```
add 5   low {1,2,3}  high {7,9}
1. low  {1,2,3,5}
2. move 5 -> high:   low {1,2,3}   high {5,7,9}
3. sizes equal, ok   median (3 + 5) / 2 = 4.0
add 0
1. low  {0,1,2,3}
2. move 3 -> high:   low {0,1,2}   high {3,5,7,9}
3. high bigger: move 3 back -> low {0,1,2,3}  high {5,7,9}   median 3.0
```

**Python detail.** `heapq` only has a min-heap (on 3.12). Store `-x` in `low` and negate when you
read it. Each add is a few O(log n) heap operations.

## Your task (`exercise.py`)
`MedianFinder` with:
- `add(num: int) -> None`: record a number.
- `median() -> float`: the median of everything added so far, as a float (`1.0`, `1.5`). Only
  called after at least one `add`.

Use `heapq`; sorting, `bisect` and `statistics` are banned inside `MedianFinder` by the tests. The
tests stream 300,000 numbers and ask for the median after every one.

Example: add 1 -> `1.0`; add 2 -> `1.5`; add 3 -> `2.0`; add -10 -> `1.5`.

**Stretch (optional): `sliding_median(nums, k) -> list[float]`**, the median of every window
`nums[i:i+k]` (`1 <= k <= len(nums)`). The tests skip it while it raises `NotImplementedError`.
New problem: values must also *leave*. Heaps can't delete from the middle, so use **lazy deletion**:
count the leaving value in a `Counter` of "dead" values, keep track of how many *valid* items each
heap holds (decide which side the leaving value was on by comparing it with `low`'s top), rebalance
on valid counts, and pop dead values only when they reach a top. Example:
`sliding_median([1, 3, -1, -3, 5, 3, 6, 7], 3) -> [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.

## Interview variants
- "99% of numbers are in [0, 100]": counting buckets plus two outlier heaps, O(1)-ish adds.
- Any percentile, not just the median: keep `len(low) == ceil(p * n)` instead of half.
- IPO / maximize capital: a min-heap of locked projects by cost feeding a max-heap of affordable
  ones by profit, the same "two heaps passing items across" move.
- Sliding window median (the stretch) is a common follow-up; in Python, mention
  `sortedcontainers.SortedList` as the practical tool, then implement lazy deletion if they insist.

## How this connects
You built the heap itself in 07 and used a size-k heap for top-k in 32. Here two heaps cooperate,
held together by invariants, the same way the monotonic deque (62) and the two-pointer water
solution (60) are held together by one. Lazy deletion reappears in Dijkstra (43, 44), where stale
heap entries are skipped when popped.
