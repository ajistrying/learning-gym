# Minimum spanning tree: Kruskal and Prim

**Why this exists.** Wire every house to the grid, lay cable between data centres, cluster points by
proximity: connect **all** nodes as cheaply as possible, with no need for a short path between any
particular pair. The cheapest set of edges that connects everything is a **minimum spanning tree**
(MST): a tree (no cycles, exactly n - 1 edges) of minimum total weight.

This is *not* a shortest-path problem. Dijkstra (43) minimises each node's distance from one source;
the MST minimises the sum of all edges used. They usually pick different edges.

## The cut property (why greedy works)

Split the nodes into two non-empty sides. The cheapest edge crossing the split is in some MST: if a
tree didn't use it, swap it in for whichever crossing edge the tree uses; the cost doesn't go up.
Both algorithms repeatedly take such an edge.

## Kruskal: cheapest edges first, skip cycles

```
sort edges by weight
for (u, v, w): if find(u) != find(v): union, take w      # else it would close a cycle
connected iff you took n - 1 edges
```

Trace on `0-2 (1), 1-2 (2), 0-1 (4), 1-3 (5), 2-3 (8)`:

```
0-2 (1) take {0,2}    1-2 (2) take {0,1,2}    0-1 (4) skip: same set
1-3 (5) take {0,1,2,3}: 3 edges = n - 1, total 8    2-3 (8) skip
```

## Prim: grow one tree from a start node

```
heap = [(0, start)]
while heap: pop (w, u); if u in tree: skip; add u, total += w; push (w', v) for u's edges to non-tree v
connected iff all n nodes were added
```

Same graph from 0: take 0; push (4,1), (1,2). Pop (1,2): take 2, push (2,1), (8,3). Pop (2,1): take 1,
push (5,3). Pop (4,1): stale, skip. Pop (5,3): take 3. Total 0 + 1 + 2 + 5 = 8.

The **stale-entry skip** is the same lazy deletion as Dijkstra; the only difference is the key: Prim
pushes the **edge weight**, Dijkstra pushes the **distance from the source**.

**Dense graphs.** For "connect all points" every pair is an edge: V^2/2 edges. Don't build them.
Keep `best[v]` = cheapest edge from the tree to v; each round pick the non-tree node with the smallest
`best`, add it, and update every other node's `best` using its distance to the new node. O(V^2), O(V)
memory.

## Complexity
- Kruskal: O(E log E) to sort, plus O(E alpha(V)) for union-find. O(V + E) space.
- Prim with a heap: O(E log V). Prim with an array: O(V^2).
- Negative weights, zero weights, parallel edges: all fine (only comparisons matter). Self-loops
  are always skipped.

## Picking a graph algorithm

| Question | Weights | Pick | Cost |
|---|---|---|---|
| Connect everything as cheaply as possible | any, sparse / edge list | Kruskal | O(E log E) |
| Connect everything as cheaply as possible | any, dense / complete | Prim with an array | O(V^2) |
| Connect everything as cheaply as possible | any, adjacency lists | Prim with a heap | O(E log V) |
| Shortest path from one source | all equal | BFS (28) | O(V + E) |
| Shortest path from one source | non-negative | Dijkstra (43) | O(E log V) |
| Shortest path from one source | negative, or a hop limit | Bellman-Ford (69) | O(V E) |

## Your task (`exercise.py`)
Undirected graphs on `0..n-1`, `edges` as `(u, v, w)`; self-loops, parallel edges and negative weights
may appear.
1. `kruskal(n, edges) -> int | None`: total MST weight, or `None` if the graph is disconnected. Sort the
   edges (the tests check you do) and use union-find.
2. `prim(n, edges) -> int | None`: the same answer, growing from node 0 with `heapq` (the tests check).
3. `min_cost_connect_points(points) -> int`: minimum total Manhattan distance to connect all points
   `(x, y)` (0 for zero or one point).

Examples: `kruskal(4, [(0, 1, 4), (0, 2, 1), (1, 2, 2), (1, 3, 5), (2, 3, 8)]) -> 8`;
`min_cost_connect_points([(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]) -> 20`.

The tests include a 60,000-node, 200,000-edge graph (O(V^2) or a BFS per edge is too slow) and
1,000 points.

## Interview variants
- **Min cost to connect all points**, **connecting cities with minimum cost**, **optimize water
  distribution** (add a virtual node 0 whose edges are "build a well here").
- **Critical and pseudo-critical edges**: rerun Kruskal forcing in / leaving out each edge.
- **Second-best MST**, **maximum spanning tree** (sort descending), **clustering into k groups**
  (stop Kruskal at k components: single-linkage clustering).

## How this connects
- **11 (union-find)** and **67**: Kruskal is "keep every edge whose union succeeds".
- **07 (binary heap)** and **43-44 (Dijkstra)**: Prim is Dijkstra with a different heap key,
  including the lazy-deletion skip.
- **10 (graph BFS/DFS)**: checking connectivity; an MST exists iff the graph is connected.
- **41 (course order)**: another greedy-by-order algorithm on graphs, for directed acyclic graphs.
- **69 (Bellman-Ford)**: the shortest-path counterpart when weights can be negative.
- **29-31 (backtracking)**: brute-forcing all spanning trees is exponential; the cut property is why
  greedy is enough here.
