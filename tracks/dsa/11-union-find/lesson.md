# Union-find (disjoint set union)

**Why this exists.** Some problems only ever ask "are these two in the same group?" while groups keep
merging: network connectivity, Kruskal's minimum spanning tree, finding duplicate accounts, counting
islands as land appears. Re-running BFS after every merge is O(V + E) each time. **Union-find**
answers it in practically O(1).

**Idea.** Each group is a tree; its root is the group's representative. Store only `parent[x]`.
- `find(x)`: follow parents until a node is its own parent. That root names the group.
- `union(a, b)`: find both roots; if different, hang one root under the other.

```
parent: [0, 0, 1, 3]      0        3        find(2): 2 -> 1 -> 0
                          |
                          1
                          |
                          2
```

**Two optimizations** (each simple, together very powerful):
- **Union by rank:** keep `rank[root]`, an upper bound on tree height. Hang the shorter tree under the
  taller one; only when ranks tie does the new root's rank grow by 1. Trees stay O(log n) tall.
- **Path compression:** after `find(x)` discovers the root, point every node on the path straight at
  it. Future finds on those nodes are one hop.

Write `find` **iteratively** (two passes: find root, then re-point): a recursive find can blow
Python's recursion limit on a deep tree.

## Your task (`exercise.py`)
`UnionFind(n)` over elements `0..n-1`, with lists `self.parent` and `self.rank`:
- `find(x) -> root` (with path compression).
- `union(a, b) -> bool`: merge by rank; return `False` if already in the same set.
- `connected(a, b) -> bool`, and `count`: an attribute holding the current number of sets.

The tests inspect `parent` to check the tree height stays logarithmic and that find compresses paths.
