# Shortest path in a maze (BFS)

**Why this pattern exists.** When every step costs the same, the shortest path is the one with the
fewest steps, and **breadth-first search** finds it. BFS explores in rings: first every cell 1 step
away, then every cell 2 steps away, and so on. The first time it reaches a cell, it got there by a
shortest route. No need to compare alternatives.

```
S . . #        distances from S:     0 1 2 #
# # . #                              # # 3 #
. . . G                              6 5 4 5   <- G reached in 5 steps
```

**Implementation details that matter**
- Use `collections.deque` and `popleft()`: a list's `pop(0)` is O(n).
- Store the distance with the cell (in the queue or in a `dist` dict/grid).
- Mark a cell visited when it is **enqueued**, not when it is dequeued, or it can be queued many times.

**Multi-source BFS.** "Distance from every cell to the *nearest* exit" sounds like one BFS per exit.
Instead, put **all exits in the queue at distance 0** before starting. The rings now grow from all
exits at once and each cell is reached first by its nearest exit. One pass, same cost as a single BFS.
(This is how "how many minutes until the infection spreads everywhere" puzzles are solved.)

## Your task (`exercise.py`)
Grids are lists of equal-length strings; `#` is a wall, everything else is open. Moves are
up/down/left/right.
1. `shortest_steps(grid, start, goal) -> int`: fewest moves from `start` to `goal` (both `(row, col)`
   tuples on open cells), or `-1` if unreachable. `start == goal` is 0 moves.
2. `distance_to_nearest_exit(grid) -> list[list[int]]`: cells marked `E` are exits. Return a grid of
   the same shape with each open cell's distance to its nearest exit (exits are 0). Walls and open cells
   that cannot reach any exit get `-1`.

Example for (2): `["E..", ".#.", "..E"] -> [[0, 1, 2], [1, -1, 1], [2, 1, 0]]`.
