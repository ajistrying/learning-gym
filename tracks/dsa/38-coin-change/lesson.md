# Making change

**Why this pattern exists.** "Fewest pieces that add up to exactly X" (coins, packet sizes, ad slots)
looks like a greedy problem, and greedy works for euro coins, but not in general: with coins
`[1, 3, 4]` and amount 6, greedy says 4 + 1 + 1 (3 coins), while 3 + 3 uses 2. DP considers every last
coin instead of guessing.

**Fewest coins.** State: `dp[a]` = fewest coins to make amount `a` (infinity if impossible).
The last coin used was some `c`, leaving `a - c`:

```
dp[0] = 0
dp[a] = 1 + min(dp[a - c] for c in coins if c <= a)

coins [1, 3, 4]
a:    0 1 2 3 4 5 6
dp:   0 1 2 1 1 2 2
```

**Counting combinations.** "How many ways to make `a`?" where `1+2` and `2+1` count as the **same**
way. Loop order decides what you count:

```
dp = [1] + [0] * amount
for c in coins:              # coins OUTER: each combination counted once,
    for a in range(c, amount + 1):    # coins are added in a fixed order
        dp[a] += dp[a - c]
```

Swap the loops (amounts outer, coins inner) and you count **ordered** sequences instead, which is exactly
the stairs problem from two exercises ago. Same table, different meaning; always say in words what
`dp[a]` counts.

**Impossible amounts.** Use `float("inf")` (or `amount + 1`, which is more than any real answer) as
"unreachable", and convert to `-1` at the end.

## Your task (`exercise.py`)
`coins` is a list of distinct positive integers, each usable any number of times; `amount >= 0`.
1. `min_coins(coins, amount) -> int`: fewest coins summing to `amount`, or `-1` if impossible.
   `min_coins(coins, 0) == 0`.
2. `count_combinations(coins, amount) -> int`: number of distinct multisets of coins summing to
   `amount` (order does not matter). `count_combinations(coins, 0) == 1`.

Examples: `min_coins([1, 3, 4], 6) == 2`, `min_coins([2], 3) == -1`,
`count_combinations([1, 2, 5], 5) == 4` (5, 2+2+1, 2+1+1+1, 1+1+1+1+1).
The tests use amounts up to 10,000 with a time limit: fill a table bottom-up (a memoized recursion
that deep hits Python's recursion limit).
