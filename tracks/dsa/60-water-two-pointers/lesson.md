# Container with most water and trapping rain water

Two "water" problems over an array of wall heights. Both are O(n^2) by brute force, both are O(n)
with **two pointers moving inward from the ends**, and in both the reason is the same: **the shorter
wall decides**.

## Container with most water

Pick two walls `l < r`; they hold `min(h[l], h[r]) * (r - l)` water. Find the best pair.

**The invariant.** Start with the widest pair `l = 0, r = n - 1`. Suppose `h[l] <= h[r]`. Every other
pair that uses `l` has a closer partner `r' < r`: narrower, and its height is still capped at `h[l]`.
So `h[l] * (r - l)` is the best `l` will ever achieve, and we just recorded it. **Discard `l`**
(`l += 1`). The invariant: *the best pair either was already recorded or lies within `[l, r]`.*
Each step shrinks the range by one, so n - 1 steps total.

```
h = 1 8 6 2 5 4 8 3 7
    l               r   min(1,7)*8 = 8    1 is shorter -> l++
      l             r   min(8,7)*7 = 49   7 is shorter -> r--   <- best
      l           r     min(8,3)*6 = 18   r--
      l         r       min(8,8)*5 = 40   tie: either; r--
      ...                                 answer 49
```

## Trapping rain water

Bars of width 1; how much rain is trapped? Water above bar `i` is

```
water[i] = min(max of h[0..i], max of h[i..n-1]) - h[i]
```

**Approach 1, prefix max + suffix max (O(n) space).** Build `left_max` left to right and `right_max`
right to left (a prefix scan with `max`, the same shape as prefix products in 59), then sum the
formula. Easy to get right; mention it first in an interview.

**Approach 2, two pointers (O(1) space).** Keep `left_max` (tallest bar in `h[0..l]`) and
`right_max` (tallest in `h[r..n-1]`). The formula needs both maxes exactly, but only the **smaller**
one matters. If `left_max < right_max`, the true right max for position `l` is at least `right_max`,
so it is bigger than `left_max` and the water at `l` is exactly `left_max - h[l]`: settle `l`, move it
right. Otherwise settle `r` symmetrically with `right_max - h[r]`.
Invariant: *every bar outside `[l, r]` has its water counted exactly.*

```
h = 0 1 0 2 1 0 1 3 2 1 2 1      (L = settle left index, R = settle right index)
L0 lm=0 +0 | R11 rm=1 +0 | L1 lm=1 +0 | L2 lm=1 +1 | R10 rm=2 +0 | R9 rm=2 +1
R8 rm=2 +0 | L3 lm=2 +0 | L4 lm=2 +1 | L5 lm=2 +2 | L6 lm=2 +1 | R7 rm=3 +0
total 6
```

**Approach 3, monotonic stack.** Keep indices of a decreasing stack (as in 24). When a taller bar
arrives, pop the dip's bottom; the new top is the left wall; add
`(min(h[left], h[i]) - h[bottom]) * (i - left - 1)`. This fills water in **horizontal layers**
instead of vertical columns. Same O(n), and it's the bridge to the histogram problem (63).

## Your task (`exercise.py`)
1. `max_water(heights: list[int]) -> int`: the largest `min(h[l], h[r]) * (r - l)` over `l < r`;
   0 for fewer than 2 walls.
2. `trapped_rain(heights: list[int]) -> int`: total units of trapped water; 0 for fewer than 3 bars.

Heights are non-negative integers. Examples: `max_water([1, 8, 6, 2, 5, 4, 8, 3, 7]) -> 49`,
`max_water([1, 1]) -> 1`, `trapped_rain([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) -> 6`,
`trapped_rain([4, 2, 0, 3, 2, 5]) -> 9`.

The tests use 100,000 bars, so O(n^2) times out.

## Interview variants
- "Prove that moving the shorter pointer never skips the answer": the predict question; say the
  invariant out loud.
- Trapping rain water II (2-D grid): a min-heap of the boundary cells, flooding inward (Dijkstra-like).
- Asked for O(1) space after the prefix-max answer: switch to approach 2.

## How this connects
Two pointers from both ends first appeared in pair sum (17) and 3sum (18); here the pointer to move
is chosen by a dominance argument instead of a sum comparison. Prefix-max arrays are prefix scans
(21, 59). The stack approach is the monotonic stack from 24 and leads directly to the largest
rectangle in a histogram (63).
