# 0/1 knapsack: subset sums

**Why this pattern exists.** "Pick a subset of items under a budget" is everywhere: which features fit in a
sprint, which files fit on a disk, can these jobs be split evenly across two machines. Each item is
**take it or leave it, at most once**. Trying every subset is 2ⁿ; DP over the budget is
O(n * budget).

## The 2D table, then the 1D trick

Classic knapsack: items with weights and values, capacity `C`, maximize value.

```
+---------------- DP method ------------------------------------------------+
| State      dp[i][c] = best value using only the first i items, total       |
|            weight <= c                                                     |
| Transition dp[i][c] = max(dp[i-1][c],                  # skip item i       |
|                           dp[i-1][c - w] + v)  if w<=c # take item i once  |
| Base       dp[0][c] = 0 (no items, no value)                               |
| Order      i increasing; within a row any order (row i reads only row i-1) |
| Answer     dp[n][C]                                                        |
| Space      one row: dp[c], with c going DOWN from C to w                   |
+---------------------------------------------------------------------------+
```

Why backwards? Row `i` must read row `i-1` values. With one array, `dp[c - w]` sits to the **left** of
`dp[c]`. Go right-to-left and the left part is still untouched, i.e. still "row `i-1`" = without this
item. Go left-to-right and `dp[c - w]` may already include this item, so you take it twice:

```
weight 2, value 3, capacity 4         forward (WRONG for 0/1)   backward (right)
start            [0, 0, 0, 0, 0]
c=2: dp[0]+3     [0, 0, 3, 0, 0]       c=4 first: dp[2]+3 = 3 -> [0,0,0,0,3]
c=3: dp[1]+3     [0, 0, 3, 3, 0]       c=3: dp[1]+3 = 3       -> [0,0,0,3,3]
c=4: dp[2]+3 = 6 [0, 0, 3, 3, 6]  <-   c=2: dp[0]+3 = 3       -> [0,0,3,3,3]
                 item used twice!                       used once
```

**Contrast with 38 (coin change).** Coins are **unbounded**: reusing a coin is the point, so that loop
runs **forward** on purpose. Same one-line transition, opposite loop direction, different problem.

## Subset sum and its disguises

Drop values: `dp[s]` = "can some subset of the items so far sum to exactly `s`?" with `dp[0] = True`,
`dp[s] |= dp[s - x]` backwards. Swap `|=` for `+=` (and `True` for `1`) and it counts subsets instead.

- **Partition equal subset sum**: split `nums` into two groups of equal sum. Odd total: impossible.
  Otherwise: is there a subset summing to `total // 2`? (The rest is the other half.)
- **Target sum**: put `+` or `-` before every number; how many sign choices give `target`? Let `P` be the
  sum of the `+` numbers and `N` of the `-` ones. `P - N = target` and `P + N = total`, so
  `P = (total + target) / 2`. Count subsets with that sum (0 ways if it is not a non-negative integer).
  A zero can be `+0` or `-0`: two different choices, and the counting DP handles it if you don't special-case.

The reduction is the interview skill: "assign each element to one of two sides" is usually subset sum.

## Your task (`exercise.py`)
All numbers are non-negative integers.
1. `max_value(weights, values, capacity) -> int`: best total value of a subset with total weight
   `<= capacity`, each item used at most once.
2. `can_partition(nums) -> bool`: can `nums` be split into two groups with equal sums? (`[] -> True`.)
3. `count_target_sum(nums, target) -> int`: number of ways to choose a sign for every number so the
   signed sum is `target` (target may be negative). `[] , 0 -> 1`.

Examples: `max_value([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9`, `can_partition([1, 5, 11, 5]) is True`,
`can_partition([1, 2, 3, 5]) is False`, `count_target_sum([1, 1, 1, 1, 1], 3) == 5`.
The tests use 100 items with a time limit, so enumerating subsets (2¹⁰⁰) is out. Fill a table.

## Interview variants
- **Last stone weight II**: smash stones pairwise; minimum leftover = `total - 2 * (largest subset sum
  <= total // 2)`. Same reachability table.
- **Ones and zeroes**: two budgets (zeros, ones): a 2D capacity table, both loops backwards.
- **Bounded knapsack** (item `i` up to `k_i` times): split into powers of two and run 0/1.
- **Reconstruct the chosen items**: keep the full 2D table and walk back: if `dp[i][c] != dp[i-1][c]`,
  item `i` was taken.

## How this connects
- 38 (coin change) is the **unbounded** knapsack: same table, forward loop, coins reusable.
- 36 (climbing stairs) counted ordered sequences; 38 counted combinations by putting coins outside;
  here each item appears in the outer loop exactly once, which is what makes it 0/1.
- 40 (edit distance) also compressed a 2D table to rows; here we go further to one row by choosing the
  direction so the cells we still need are not overwritten yet.
- 29 (subsets) enumerated all 2ⁿ subsets; DP works when only the **sum** matters, not which subset.
