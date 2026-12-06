# Largest rectangle in a histogram

**The problem.** Bars of width 1 with heights `h`. Find the largest axis-aligned rectangle inside
the histogram. `[2, 1, 5, 6, 2, 3] -> 10` (height 5 over the bars 5 and 6).

**First principles.** Any rectangle is as tall as the **shortest bar it covers**. Flip it around:
for each bar `i`, take it as the shortest bar and stretch as far as possible. It stretches left until
the nearest bar lower than `h[i]`, and right until the nearest bar lower than `h[i]`:

```
area(i) = h[i] * (right_smaller(i) - left_smaller(i) - 1)
```

The answer is the max over i. Finding nearest smaller neighbours one by one is O(n^2); a
**monotonic stack** finds them all in one pass (this is "next greater element" from 24, flipped).

**The stack.** Keep indices whose heights increase from bottom to top. When bar `i` arrives and is
lower than the top, then `i` is the **right boundary** of the top bar, and the element *under* it in
the stack is its **left boundary** (everything between was taller and already popped). So pop, score,
repeat, then push `i`.

```
h = 2 1 5 6 2 3 [0 sentinel]
i=0 2: push                      stack [0]
i=1 1: pop 0 (2): left -1, width 1-(-1)-1 = 1, area 2      push -> [1]
i=2 5, i=3 6: push               [1, 2, 3]
i=4 2: pop 3 (6): left 2, width 1, area 6
       pop 2 (5): left 1, width 2, area 10   <- best
       push                      [1, 4]
i=5 3: push                      [1, 4, 5]
i=6 0 (sentinel): pop 5 (3): width 1, area 3; pop 4 (2): left 1, width 4, area 8;
                  pop 1 (1): left -1, width 6, area 6
```

**The sentinel.** Appending a height-0 bar forces every remaining index off the stack inside the
same loop, so you write the area formula once. Some people also put a sentinel at the bottom of the
stack (index -1); `left = stack[-1] if stack else -1` does the same job.

**Ties.** Popping on `>=` is fine: a bar equal to the new one gets a too-short width, but the last
equal bar to be popped later covers the full span. The maximum is still found.

**Complexity.** Every index is pushed once and popped once: O(n) time, O(n) space.

## Stretch: maximal rectangle of 1s in a binary matrix

Treat each row as the floor of a histogram: `bars[c]` = number of consecutive `1`s ending at this
row in column `c` (reset to 0 on a `0`). The largest all-ones rectangle whose bottom edge is on this
row is `largest_rectangle(bars)`. Do that for every row: O(rows * cols).

```
1 0 1 0 0      bars 1 0 1 0 0
1 0 1 1 1      bars 2 0 2 1 1
1 1 1 1 1      bars 3 1 3 2 2  -> histogram best 6 (height 2 over the last 3 columns)
1 0 0 1 0      bars 4 0 0 3 0
```

## Your task (`exercise.py`)
1. `largest_rectangle(heights: list[int]) -> int`: area of the largest rectangle; `[] -> 0`. Do not
   mutate `heights` (append the sentinel to a copy, or iterate over `heights + [0]`).
2. `maximal_rectangle(grid: list[str]) -> int`: area of the largest rectangle containing only `"1"`s
   in a grid given as equal-length strings of `"0"`/`"1"`; `[] -> 0`. Reuse `largest_rectangle`.

Examples: `largest_rectangle([2, 1, 5, 6, 2, 3]) -> 10`, `largest_rectangle([2, 4]) -> 4`,
`maximal_rectangle(["10100", "10111", "11111", "10010"]) -> 6`.

The tests use 100,000 bars and a 300 x 300 grid, so O(n^2) per histogram times out.

## Interview variants
- Count all-ones submatrices, or the largest *square* (a simpler DP: `min` of three neighbours + 1).
- Maximum of `min(subarray) * len(subarray)` or `min * sum`: the same "each element as the minimum"
  stack, with prefix sums for the sum version.
- Sum of subarray minimums: count, for each element, how many subarrays it is the minimum of, using
  previous-smaller and next-smaller boundaries.

## How this connects
This is the monotonic stack from 24 (next greater, here next smaller) with both boundaries read off
the stack at pop time. The stack-based rain-water solution in 60 is its close cousin. The matrix
stretch is a classic "reduce 2-D to many 1-D problems" move you'll see again in DP (72+) and in
counting submatrices.
