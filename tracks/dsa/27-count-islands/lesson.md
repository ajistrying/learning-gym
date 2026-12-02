# Count islands in a grid

**Why this pattern exists.** A grid is a graph in disguise: every cell is a node and its up/down/
left/right neighbors are its edges. You don't build an adjacency list; you compute neighbors on the
fly. "How many separate blobs?", "how big is the biggest region?", "fill this area with paint" are all
**connected components** on that implicit graph, found by **flood fill**.

```
#  #  .  .  #        three islands:
#  .  .  #  #          {(0,0),(0,1),(1,0)}
.  .  .  .  .          {(0,4),(1,3),(1,4)}
.  #  #  .  .          {(3,1),(3,2)}
```

**The recipe**
1. Scan every cell.
2. When you find land you haven't visited, that is a new island: count it, then flood fill it (BFS or
   DFS) to mark every connected land cell as visited.
3. The neighbors of `(r, c)` are `(r-1, c), (r+1, c), (r, c-1), (r, c+1)`, kept only if they are
   inside the grid, land, and not yet visited.

**Iterative, not recursive.** A recursive DFS on a big island can nest tens of thousands of calls,
past Python's recursion limit. Use an explicit stack (a list) or a `deque` queue. Mark a cell visited
when you **push** it, so it is never pushed twice.

**Don't mutate the input.** Overwriting land with water is a common trick, but surprising for callers.
Keep a separate `visited` set (or a boolean grid).

Diagonal cells are **not** neighbors here.

## Your task (`exercise.py`)
The grid is a list of equal-length strings: `"#"` is land, `"."` is water.
1. `count_islands(grid) -> int`: the number of 4-directionally connected land regions.
2. `largest_island(grid) -> int`: the number of cells in the biggest island, `0` if there is no land.

An empty grid (`[]`) has 0 islands. The tests include a 300x300 grid.
