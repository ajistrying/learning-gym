# Graph: adjacency list, BFS and DFS

**Why this exists.** Lots of data is "things connected to things": road maps, friends, web pages,
package dependencies. A **graph** is nodes plus edges. The usual way to store it is an **adjacency
list**: for each node, the list of its neighbors. It takes O(V + E) space, unlike an adjacency matrix,
which wastes V*V cells on sparse graphs.

```
A - B          adj = {A: [B, C],
|   |                 B: [A, D],
C   D - E             C: [A],
                      D: [B, E],
                      E: [D]}
```

**Two ways to explore**
- **BFS** (breadth-first) uses a **queue**: visit the start, then all nodes 1 edge away, then 2 edges
  away... It finds shortest paths in unweighted graphs. Mark a node visited when you *enqueue* it, so
  it is never queued twice.
- **DFS** (depth-first) uses recursion (or an explicit stack): go as deep as possible along one
  neighbor before backing up. It is the basis of cycle detection, topological sort, and flood fill.

Both need a **visited** set because graphs have cycles.

From A in the graph above: BFS = A B C D E. DFS (neighbors in insertion order) = A B D E C.

## Your task (`exercise.py`)
Implement an **undirected** `Graph` with `self.adj: dict[node, list[node]]`:
- `add_node(u)`, `add_edge(u, v)` (adds both nodes if new, and the edge both ways; ignore duplicate
  edges). `neighbors(u) -> list` in insertion order.
- `bfs(start) -> list`: visit order. `dfs(start) -> list`: recursive pre-order visit order. Both explore
  neighbors in insertion order.
- `has_path(a, b) -> bool`, and `components() -> int`: number of connected components.

For `dfs`, the order must match the recursive version, but the tests run it on a 50,000-node path, far
past Python's recursion limit (about 1000 frames). So write it with an **explicit stack**: pop a node,
skip it if already visited, otherwise mark and record it, then push its neighbors in *reverse* so the
first neighbor is popped next. Everything must stay O(V + E) (the same test has a time limit).
