# Sliding window maximum

**The problem.** For every window of `k` consecutive numbers, report its maximum. Brute force
recomputes `max` over k items per window: O(n k), which is O(n^2) when k is about n/2. A heap gives
O(n log n). A **monotonic deque** gives O(n).

**First principles: who can still win?** Suppose the window holds an old value 2 and a newer value 4.
The 2 will leave the window *before* the 4, and while both are inside, 4 beats it. So **2 is
dominated: it can never be a maximum again. Throw it away.** If you always discard dominated
elements, what remains is strictly decreasing from oldest to newest, and the oldest survivor is
the maximum.

That gives two kinds of removal, one at each end, which is exactly what a deque is for:

- **Back:** before pushing `nums[i]`, pop every element `<= nums[i]` (they are dominated).
- **Front:** if the front index is `<= i - k`, it has slid out of the window; pop it.

Store **indices**, not values: you need the index to know when the front expires (and duplicates
stay unambiguous).

```
nums = 1 3 -1 -3 5 3 6 7, k = 3          deque shows values (indices stored)
i=0  1    deque [1]
i=1  3    pop 1        [3]
i=2 -1                 [3, -1]           window 1 3 -1   -> 3
i=3 -3                 [3, -1, -3]       window 3 -1 -3  -> 3
i=4  5    pop -3,-1,3  [5]               window -1 -3 5  -> 5
i=5  3                 [5, 3]            -> 5
i=6  6    pop 3, 5     [6]               -> 6
i=7  7    pop 6        [7]               -> 7
```

**Why O(n).** Each index is appended once and removed at most once (from one end or the other). The
`while` inside the `for` does at most n pops in total: the same amortized argument as the monotonic
stack (24). Space is O(k).

**Equal values.** Popping `<=` (not `<`) keeps the deque strictly decreasing; the newer copy of an
equal value lives longer, so keeping it instead is always safe.

## Your task (`exercise.py`)
`window_max(nums: list[int], k: int) -> list[int]`: the maximum of every window `nums[i:i+k]`, in
order (`len(nums) - k + 1` values). `1 <= k <= len(nums)` when `nums` is non-empty; `[] -> []`.
Use `collections.deque`; `heapq` is banned by the tests (a heap is fine in an interview, but it
isn't the point here).

Examples: `window_max([1, 3, -1, -3, 5, 3, 6, 7], 3) -> [3, 3, 5, 5, 6, 7]`,
`window_max([9, 8, 7, 6], 2) -> [9, 8, 7]`.

The tests use 200,000 numbers with k = 50,000.

## Interview variants
- Sliding window minimum: flip the comparison.
- "Shortest subarray with sum at least K" (negatives allowed): a monotonic deque over prefix sums.
- "Max of a queue in O(1)": the same deque beside a normal queue, or the two-stack queue where each
  stack stores running maxima (see the cp-algorithms resource).
- Constrained subsequence sum / jump game VI: DP where `dp[i] = nums[i] + max(dp[i-k..i-1])`, and that
  max is a sliding window maximum.

## How this connects
It is the monotonic stack from 24 with one extra door at the front for expiry, on top of the
fixed-size window from 61. The "discard what is dominated" argument is the same one behind the
two-pointer water problems (60) and the histogram stack (63).
