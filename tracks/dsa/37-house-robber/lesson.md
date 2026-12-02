# Best non-adjacent picks

**Why this pattern exists.** "Pick items to maximize value, but some picks exclude others" is the
heart of scheduling and resource problems. Greedy (always grab the biggest) fails: in `[3, 4, 3]`
greedy takes 4, but 3 + 3 = 6 is better. Trying every subset is 2^n. DP works because the choice at
item `i` only interacts with item `i - 1`.

**State and transition.** `best[i]` = the best total using items `0..i`. For item `i` there are two
options:
- **skip it:** `best[i - 1]`;
- **take it:** then item `i - 1` is forbidden, so `best[i - 2] + v[i]`.

`best[i] = max(best[i - 1], best[i - 2] + v[i])`. Only the last two values are ever needed, so two
variables replace the table.

```
v:      2   7   9   3   1
best:   2   7  11  11  12
              (2+9) (keep) (11+1)
```

**Circular variant.** Now the items sit in a circle: the first and last are neighbors too. Any valid
choice leaves out the first item or leaves out the last item (or both). So the answer is
`max(linear(v[1:]), linear(v[:-1]))`. Break a circular constraint by solving two linear cases; the trick
appears again and again. Careful with a single item: it is not its own neighbor.

## Your task (`exercise.py`)
All values are non-negative integers.
1. `max_loot(values) -> int`: maximum sum of values with no two picked items adjacent in the list.
   `[] -> 0`.
2. `max_loot_circle(values) -> int`: same, but the first and last items are also adjacent. A single
   item can be picked: `[5] -> 5`.

Examples: `max_loot([2, 7, 9, 3, 1]) == 12`, `max_loot([3, 4, 3]) == 6`,
`max_loot_circle([2, 3, 2]) == 3`, `max_loot_circle([1, 2, 3, 1]) == 4`.
