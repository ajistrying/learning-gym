# Word search and N-Queens (backtracking with pruning)

**Why this pattern exists.** In 29-31 you enumerated *everything* (all subsets, all orderings). Most
search problems instead have **constraints**, and the art is rejecting a partial answer as early as
possible, so whole subtrees of the search are never visited. That's **pruning**: the same
choose / explore / un-choose skeleton, plus a cheap "can this still work?" test at every step.

## Part 1: word search in a grid

Find whether `word` can be spelled by moving up/down/left/right between cells, never using a cell twice.

**State.** `(r, c, i)`: we are at cell (r, c) trying to match `word[i]`. The path so far is the
partial answer, and "never twice" is the constraint.

```
dfs(r, c, i):
    if out of bounds or board[r][c] != word[i]: return False     # prune
    if i == len(word) - 1: return True
    board[r][c] = '#'                                             # choose: mark used
    found = any(dfs(neighbor, i + 1) for the 4 neighbors)         # explore
    board[r][c] = word[i]                                         # un-choose: restore
    return found
```

Marking the cell in the board itself is the cheapest "visited" set, and **restoring** it is what
makes it backtracking: when you return, the cell is free for some *other* path. (A visited set
that never forgets, like flood fill in 27, would wrongly block those paths.)

Trace for `"SEE"` on

```
A B C E          start at every 'S': (1,0) -> neighbors A, A, F: no 'E'  -> fail
S F C S          (1,3): mark, try (0,3)='E' (i=1): mark, its neighbors C, S(marked '#')... fail,
A D E E                 unmark; try (2,3)='E' (i=1): neighbor (2,2)='E' (i=2) -> True
```

**Pruning that matters.** The worst case is a board full of the same letter: every self-avoiding walk
matches the prefix, millions of them, and the search only fails at the last letter. A one-line check
first, "does the board even have enough of each letter?", answers such cases in O(R*C + L). Bonus:
if the last letter is rarer than the first, search the reversed word (fewer starting points).

## Part 2: N-Queens

Place n queens on an n x n board so no two attack each other (same row, column, or diagonal).

**Shrink the search space by construction.** Exactly one queen per row, so decide row by row: the
choice at row r is a column. That alone cuts n^(n^2)-ish boards to n^n, and the column constraint to n!.

**O(1) constraint checks with sets.**

```
cols  : columns already used
diag  : r - c for each queen   ('\' diagonals: r - c is constant along them)
anti  : r + c for each queen   ('/' diagonals: r + c is constant along them)

      c: 0  1  2  3
r=0      .  Q  .  .        queen (0,1): cols {1}, diag {-1}, anti {1}
r=1      .  .  .  Q        (1,0)? r+c = 1 in anti -> attacked. (1,2)? r-c = -1 in diag -> attacked.
r=2      Q  .  .  .        (1,3): free. Continue with row 2...
r=3      .  .  Q  .
```

Add to the three sets before recursing into the next row, remove after. A row with no free column
means a dead end: return and let the previous row try its next column.

Counts: n = 1..10 gives 1, 0, 0, 2, 10, 4, 40, 92, 352, 724.

## Complexity
- Word search: O(R * C * 3^L) worst case (3 directions after the first step), O(L) stack.
  The letter-count check is O(R * C + L).
- N-Queens: at most n! placements, far fewer in practice; O(n) for the sets and the recursion.

## Which search for a grid problem?

| Question | Pick |
|---|---|
| Is any path possible / which cells are connected? | flood fill DFS/BFS, mark forever (27) |
| Fewest steps between two cells | BFS (28) |
| Does a path spelling a specific sequence exist (no cell reuse)? | backtracking, mark and **unmark** (this one) |
| Many words at once | trie + backtracking (71) |
| Place items under constraints (queens, sudoku) | backtracking with constraint sets |

## Your task (`exercise.py`)
1. `exist(board, word) -> bool`: `board` is a non-empty list of lists of single characters, `word` is
   non-empty. Adjacent = up/down/left/right; each cell at most once per word. You may modify `board`
   while searching, but it must be back to its original state when you return.
2. `solve_n_queens(n) -> list[list[str]]`: every solution as n strings of `'Q'` and `'.'`, any order.
3. `total_n_queens(n) -> int`: the number of solutions.

No `itertools` (the tests check). Examples: on the board `ABCE / SFCS / ADEE`, `"ABCCED"` and `"SEE"`
exist but `"ABCB"` does not; `total_n_queens(8) == 92`.

The tests include a 6 x 6 board of `'A'` searched for words it cannot contain (prune first), and
`total_n_queens(10)` under a time limit.

## Interview variants
- **Sudoku solver**: three families of constraint sets (rows, columns, boxes), the same skeleton.
- **N-Queens II** (count only), **word search on a board with repeated letters**.
- **Bitmask N-Queens**: the three sets become three integers; `free = ~(cols | diag | anti) & full`,
  take the lowest bit with `free & -free`. Very fast, a common follow-up.
- **Path with maximum gold**, **unique paths III**: grid backtracking where every cell is visited
  at most once.

## How this connects
- **29-31 (subsets, permutations, combination sum)**: the same choose / explore / un-choose template;
  N-Queens is "permutations of columns with extra pruning".
- **27 (count islands)** and **28 (grid shortest path)**: the grid DFS/BFS moves; the difference is
  unmarking on the way back.
- **09 (trie)** and **71 (word search II)**: searching for many words at once shares prefixes in a trie
  so one grid walk serves all of them.
- **10 (graph BFS/DFS)** and **66**: the marked cells are exactly DFS's "on the current path" (GRAY)
  state from cycle detection.
- **11 (union-find)** and **41-44**: when a question only needs connectivity or shortest distances,
  those polynomial tools beat exponential backtracking; reach for backtracking only when you need the
  paths or placements themselves.
