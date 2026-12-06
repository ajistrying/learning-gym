# Longest increasing subsequence

**Why this pattern exists.** "Longest chain where each item beats the previous one" shows up as version
histories, stacking boxes, scheduling nested envelopes, and the "minimum deletions to make it sorted"
question (that is `n - LIS`). It is also the cleanest example of a DP that you first solve in O(n²), then
speed up by changing what the table stores.

A **subsequence** keeps order but may skip elements. Here "increasing" means **strictly** increasing.
`[10, 9, 2, 5, 3, 7, 101, 18]` has LIS length 4, e.g. `2, 3, 7, 18`.

## Step 1: the O(n²) DP

The trap is the state "LIS of the first i elements": to extend it you need to know its last value, which
that state forgets. Fix it by pinning the end.

```
+---------------- DP method ------------------------------------------------+
| State      dp[i] = length of the longest increasing subsequence ENDING     |
|            at index i (nums[i] is its last element)                        |
| Transition dp[i] = 1 + max(dp[j] for j < i if nums[j] < nums[i])           |
|            (or 1 if no smaller earlier element)                            |
| Base       every dp[i] starts at 1 (nums[i] alone)                         |
| Order      i from left to right; dp[i] only reads dp[j], j < i            |
| Answer     max(dp), NOT dp[n-1]: the LIS may end anywhere                 |
| Space      O(n); can't drop to O(1), any earlier j may be the best one     |
+---------------------------------------------------------------------------+

nums:  10   9   2   5   3   7  101  18
dp:     1   1   1   2   2   3   4   4
```

## Step 2: O(n log n) with a `tails` array (patience sorting)

Change the question. Instead of "best length ending at i", keep, for every length `k`, the **smallest
possible last value** of an increasing subsequence of length `k + 1`:

```
tails[k] = smallest tail of any increasing subsequence of length k + 1 seen so far
```

A small tail is always better: anything that extends a run ending in 7 also extends one ending in 3.

For each new `x`, find the first slot whose tail is `>= x` (`bisect_left`):
- no such slot: `x` extends the longest run, `append` it;
- otherwise `x` makes a run of that length with a smaller tail: overwrite `tails[k] = x`.

```
x=10  [10]
x=9   [9]                 9 is a better (smaller) tail for length 1
x=2   [2]
x=5   [2, 5]              extends
x=3   [2, 3]              better tail for length 2
x=7   [2, 3, 7]
x=101 [2, 3, 7, 101]
x=18  [2, 3, 7, 18]       len(tails) = 4
```

**Why `tails` stays sorted** (so binary search is legal): take any run of length `k + 2` ending in
`tails[k+1]`. Drop its last element and you have a run of length `k + 1` whose tail is strictly smaller.
So the best tail for length `k + 1` is `< tails[k+1]`. Each update keeps this: when we overwrite
`tails[k]` with `x`, `bisect_left` chose `k` so that `tails[k-1] < x <= tails[k]`, and the order holds.

Like piles in the card game patience: each card goes on the leftmost pile whose top is `>=` it; the
number of piles is the LIS length.

**`tails` is not an LIS.** It mixes tails from different runs (see the predict question).

## Step 3: reconstruct one LIS

Store indices next to the values: `tail_idx[k]` = index in `nums` of `tails[k]`. When `x = nums[i]`
lands in slot `k`, its predecessor is whatever ended the length-`k` run at that moment:
`parent[i] = tail_idx[k - 1]`. At the end, start from `tail_idx[-1]` and follow `parent` back, then
reverse. Same idea as rebuilding a path from a BFS: store "where did I come from", walk it backwards.

**Strict vs non-strict.** `bisect_left` replaces an equal value, so equal values never chain (strict).
`bisect_right` lets an equal value extend: longest **non-decreasing** subsequence.

## Your task (`exercise.py`)
All functions take a list of integers (possibly empty, possibly with duplicates and negatives) and must
not modify it.
1. `lis_length_quadratic(nums) -> int`: the O(n²) DP above. Tested only on small inputs.
2. `lis_length(nums) -> int`: the same answer in O(n log n). The tests run 100,000 elements with a time
   limit: O(n²) is about 5 * 10⁹ steps and fails.
3. `longest_increasing_subsequence(nums) -> list[int]`: one longest strictly increasing subsequence (the
   values, in order). Any valid one is accepted. Also run on 100,000 elements, so O(n log n).

Examples: `lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4`, `lis_length([7, 7, 7]) == 1`,
`lis_length([]) == 0`; `longest_increasing_subsequence([0, 1, 0, 3, 2, 3])` could be `[0, 1, 2, 3]`.

## Interview variants
- **Russian doll envelopes** (nest `(w, h)` pairs): sort by width ascending and height **descending**,
  then LIS on heights. The descending tie-break stops two envelopes of equal width from nesting.
- **Minimum deletions to make an array sorted**: `n - LIS` (non-decreasing if equal is allowed).
- **Number of LIS**: O(n²) DP with a parallel count array (see the follow-up).
- **Longest chain of pairs / box stacking**: sort, then LIS (or a greedy for intervals).

## How this connects
- 36 (climbing stairs) used `dp[i]` from a fixed number of predecessors; here `dp[i]` looks at **every**
  earlier `j`, which is where the O(n²) comes from.
- 40 (edit distance / LCS) is the two-sequence cousin: LIS of `nums` equals the LCS of `nums` and
  `sorted(set(nums))`, but that costs O(n²) too.
- 14 (binary search) is the speed-up here: `bisect_left` is the lower bound you wrote by hand.
- The O(n²) → O(n log n) move (store "best value per length" instead of "best length per index") is a
  general trick: swap the roles of index and value when the value side is monotonic.
