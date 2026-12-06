# Interval scheduling: most non-overlapping intervals, fewest arrows

**Why this pattern exists.** One room, many requested bookings: accept as many as possible. One
scheduler, many jobs with fixed windows. Balloons on a line, popped by vertical arrows. These are all
the **interval scheduling** problem, the textbook case where a greedy rule is provably optimal, and the
textbook case for learning *how* to prove it: the **exchange argument**.

**Three greedy rules that sound right (only one is):**

| Rule | Counterexample | Greedy | Best |
|---|---|---|---|
| earliest start | `(1,10) (2,3) (4,5)` | picks (1,10) only: 1 | 2 |
| shortest first | `(1,5) (4,7) (6,10)` | picks (4,7), blocks both: 1 | 2 |
| fewest conflicts | an 11-interval layout (in the tests) | 3 | 4 |
| **earliest finish** | none: provably optimal | | |

**The algorithm.** Sort by end. Walk through; take an interval if it starts at or after the end of the
last one you took.

```
input sorted by end: (1,2) (2,3) (1,3) (3,4)
(1,2): take          free from 2
(2,3): 2 >= 2 take   free from 3
(1,3): 1 < 3 skip
(3,4): 3 >= 3 take   -> 3 intervals
```

**Why earliest finish is optimal (exchange argument).** Let `g1` be the interval that finishes first
overall, and take any optimal solution `OPT`, sorted by end, with first interval `o1`. Since `g1` ends
no later than `o1`, swap `o1` for `g1`: `g1` ends before everything else in `OPT` starts (because `o1` did,
and `g1` ends even earlier), so the result is still valid and has the same size. So **some optimal
solution starts with the greedy choice**. Remove `g1` and everything overlapping it; the rest is the same
problem, smaller. By induction greedy is optimal. The general recipe:
1. Take an optimal solution that differs from greedy.
2. Swap in greedy's choice at the first difference; show it stays valid and no worse.
3. Repeat until it *is* greedy's solution.

**Minimum arrows is the same algorithm in disguise.** Sort balloons by end; shoot at the end of the first
balloon (as far right as possible while still hitting it, so it also hits as many later balloons as
possible). Skip every balloon that starts at or before that x; the next one needs a new arrow. The
number of arrows equals the maximum number of pairwise disjoint balloons: each arrow can pop at most one
of a disjoint set, and greedy's arrows are placed at the ends of exactly such a set.

**Open vs closed, again.** Bookings are half-open `[start, end)`: `(1,2)` and `(2,3)` don't conflict, use
`s >= free_from`. Balloons are closed `[start, end]`: an arrow at x=2 pops both `(1,2)` and `(2,3)`, so
a new arrow is needed only when `s > last_shot`. Exercise 34 had the same distinction.

**When greedy fails: weighted intervals.** Give each interval a value and maximise the total value.
Earliest finish on `(0,3) worth 1`, `(0,10) worth 100` takes the 1. Highest value first on `(0,10) worth
100`, `(0,5) worth 60`, `(5,10) worth 60` takes 100 instead of 120. No local rule survives; you need
DP: sort by end, `best[i] = max(best[i-1], value[i] + best[p(i)])` where `p(i)` is the last interval
ending before `i` starts (binary search). That is **weighted interval scheduling**, O(n log n).

**Complexity.** O(n log n) for the sort, then an O(n) sweep; O(n) space for the sorted copy.

## Your task (`exercise.py`)
- `max_non_overlapping(intervals) -> int`: intervals are half-open `(start, end)` with `start < end`;
  return the largest number you can choose with no two overlapping (touching is fine).
  (LeetCode's "minimum removals to make the rest non-overlapping" is `len(intervals)` minus this.)
- `min_arrows(balloons) -> int`: balloons are closed `(start, end)` with `start <= end`; an arrow at x
  pops every balloon with `start <= x <= end`. Return the fewest arrows that pop all of them.

Don't modify the input. Examples: `max_non_overlapping([(1,2),(2,3),(3,4),(1,3)]) -> 3`;
`min_arrows([(10,16),(2,8),(1,6),(7,12)]) -> 2`; `min_arrows([(1,2),(2,3),(3,4),(4,5)]) -> 2`.

## Interview tips and variants
- Say *why* end, not start: "finishing early leaves the most room for the rest", then the swap argument.
  Interviewers often ask "how do you know that's optimal?" and this is the answer.
- Watch for overflow-style traps in other languages (balloon coordinates near +/-2^31); not an issue in
  Python, but sort with a key, don't subtract.
- Variants: meeting rooms I (can one person attend all? sort and check neighbours); meeting rooms II
  (35, a heap: that's *partitioning* intervals, minimise rooms, a different greedy); maximum length of a
  pair chain (same as max non-overlapping, strict); video stitching / interval covering (greedy by start,
  extend to the farthest end, like jump game II).

## How this connects
Sorting intervals and sweeping comes from merge intervals (34) and meeting rooms (35). The "frontier"
greedy of jump game (56) proved itself by *staying ahead*; this one by *exchanging*. Next, 58 proves a
greedy with a *counting* argument. Weighted interval scheduling is the bridge into DP (36+).
