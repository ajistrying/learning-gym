# Smallest truck that ships on time

**Why this pattern exists.** Some problems ask for the *minimum* value that makes something possible.
Computing it directly is hard, but **checking** a candidate is easy. If feasibility is monotone (a
bigger truck never makes things worse), binary search the candidate value with the check as the
predicate. This is the same `first_true` idea as the last exercise, now with a real-world check.

**The problem.** Packages must leave a warehouse in their given order. Each day one truck is loaded
with consecutive packages until the next one would exceed its capacity, then it leaves. With capacity
`c`, how many days does it take? Find the smallest `c` that finishes within `days`.

**The check is greedy.** For a fixed capacity, filling each truck as full as possible is optimal: never
leaving room early can only help later days. One linear pass counts the days.

```
weights [3 2 2 4 1 4], days = 3
c = 6: [3 2] [2 4] [1 4]        -> 3 days  ok
c = 5: [3 2] [2] [4 1] [4]      -> 4 days  too many
answer: 6
```

**Bounds.** The capacity must hold the heaviest package (`lo = max(weights)`), and `sum(weights)`
always works in one day (`hi`). Between them: F F F ... T T T. Binary search finds the first T in
`O(log(sum))` checks, each O(n).

Trying every capacity from `lo` up would cost O(n * (sum - max)), which is hopeless when the weights are
large.

## Your task (`exercise.py`)
1. `days_needed(weights, capacity) -> int`: days used by the greedy loading. Assume
   `capacity >= max(weights)`.
2. `min_capacity(weights, days) -> int`: smallest capacity that ships all packages, in order, within
   `days` days. `weights` is non-empty, all positive; `1 <= days`.

Examples: `min_capacity([3, 2, 2, 4, 1, 4], 3) == 6`, `min_capacity([1, 2, 3, 4, 5], 1) == 15`,
`min_capacity([7, 2, 5, 10, 8], 5) == 10`.
