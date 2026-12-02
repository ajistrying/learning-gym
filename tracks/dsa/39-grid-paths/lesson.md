# Paths through a grid

**Why this pattern exists.** When a problem has *two* changing parameters (a row and a column, a
position in each of two strings, an item index and a remaining capacity), the state is a pair and the
table is 2D. Grids are the most visual introduction: each cell's answer depends on the cells you can
arrive from.

**Counting paths.** You move only right or down. You can enter cell `(r, c)` from above `(r-1, c)` or
from the left `(r, c-1)`, so

```
paths[r][c] = paths[r-1][c] + paths[r][c-1]        (0 if the cell is blocked)
paths[0][0] = 1 if the start is open

open 3x3:          with an obstacle:
1 1 1              1 1 1
1 2 3              1 # 1
1 3 6              1 1 2
```

Fill row by row, left to right: when you reach a cell, both cells it depends on are already done.
That **fill order** is the whole game in table DP: compute dependencies first.

**Cheapest path.** Same shape, `min` instead of `+`:

```
cost[r][c] = grid[r][c] + min(cost[r-1][c], cost[r][c-1])
```

The first row and first column have only one way in; handle them so you never read off the grid
(or treat outside cells as 0 paths / infinite cost).

**Space.** Each row only reads the row above, so one row of length C, updated in place left to right,
is enough: `row[c] += row[c-1]`.

## Your task (`exercise.py`)
Moves are right or down only.
1. `count_paths(grid) -> int`: `grid` is a list of equal-length strings, `.` open and `#` blocked. Count
   paths from the top-left to the bottom-right cell. If either is blocked, the answer is 0.
   Must handle 100x100 (the count is a big integer; that's fine).
2. `min_path_cost(costs) -> int`: `costs` is a non-empty list of equal-length lists of non-negative ints;
   return the minimum sum of the cells on a path from top-left to bottom-right, both included.

Examples: `count_paths(["...", ".#.", "..."]) == 2`,
`min_path_cost([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7`.
