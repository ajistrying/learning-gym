# Counting ways up the stairs

**Why this pattern exists.** Some recursive solutions call the same subproblem again and again. Counting
the ways to climb `n` stairs taking 1 or 2 steps: the last move was either a 1-step (from `n-1`) or a
2-step (from `n-2`), so `ways(n) = ways(n-1) + ways(n-2)`. Correct, but naive recursion recomputes
`ways(n-2)` twice, `ways(n-3)` three times, ... exponential. **Dynamic programming** is recursion that
stores each subproblem's answer and never computes it twice.

```
ways(5)
├── ways(4)
│   ├── ways(3) ...
│   └── ways(2)        <- computed here
└── ways(3)
    ├── ways(2)        <- and again here
    └── ways(1)
```

**Two styles**
- **Memoization (top-down):** keep the recursion, cache results (`functools.cache` or a dict).
- **Tabulation (bottom-up):** fill a table from the base cases upward:
  `dp[0] = 1; dp[i] = sum(dp[i - s] for s in steps if i >= s)`. No recursion depth limits.

**The DP checklist** you will reuse in every DP problem:
1. **State:** what does `dp[i]` mean, in words? ("number of ways to stand on stair i")
2. **Transition:** how does `dp[i]` follow from smaller states?
3. **Base case:** `dp[0] = 1` (one way to be at the bottom: do nothing).
4. **Answer:** which state? (`dp[n]`)
5. **Space:** if `dp[i]` only needs the last few entries, keep only those.

**Min-cost variant.** Step `i` costs `cost[i]` to stand on. You may start on step 0 or 1 and climb 1 or
2 at a time; the top is just past the last step. State: `dp[i]` = cheapest way to *reach* position
`i`; `dp[i] = min(dp[i-1] + cost[i-1], dp[i-2] + cost[i-2])`.

## Your task (`exercise.py`)
1. `count_ways(n, steps=(1, 2)) -> int`: number of ordered step sequences, using sizes from `steps`,
   that sum to exactly `n`. `count_ways(0) == 1`. Must handle `n = 1000` (big integers are fine) in
   under a second. Recursion 1000 deep exceeds Python's default recursion limit, so tabulate here.
2. `min_cost_to_top(cost) -> int`: as described above. `min_cost_to_top([10, 15, 20]) == 15`,
   `min_cost_to_top([]) == 0`. The tests pass lists of 100,000 costs, so this one must be iterative too.

Examples: `count_ways(4) == 5`, `count_ways(4, (1, 3)) == 3`, `count_ways(3, (2,)) == 0`.
