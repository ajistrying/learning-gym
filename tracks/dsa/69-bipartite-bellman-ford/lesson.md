# Bipartite check and Bellman-Ford (k stops, negative cycles)

Two tools that finish the graph toolkit: one decides whether a graph splits cleanly into two sides,
the other finds shortest paths when Dijkstra's assumptions (non-negative weights, no hop limit)
don't hold.

## Part 1: bipartite check (2-coloring)

**Why.** "Split these people into two teams so no two rivals share a team", "can these jobs run on
two machines without conflicts?", "is this matching problem well-formed?": all ask whether the graph
is **bipartite**, meaning its nodes can be colored with two colors so every edge joins different colors.

**First principle.** A graph is bipartite **iff it has no odd-length cycle.** Walking around a cycle
alternates colors, so you get back to the start with the same color only after an even number of steps.

**Algorithm.** BFS from any uncolored node, color it 0, give every newly discovered neighbor the
opposite color. If an edge ever joins two nodes of the **same** color, an odd cycle exists: not
bipartite. Repeat from every uncolored node, because a disconnected graph can hide an odd cycle in
any component. A self-loop is a cycle of length 1: never bipartite.

```
triangle 0-1, 1-2, 2-0        square 0-1, 1-2, 2-3, 3-0
color 0=A                     color 0=A
  1=B, 2=B (both from 0)        1=B, 3=B
  edge 1-2: B-B  -> False       2=A (from 1); edge 2-3: A-B ok, 3-0: B-A ok -> True
```

O(V + E). DFS works too, but use BFS (or an explicit stack): the tests include a 200,000-node path.

## Part 2: Bellman-Ford

**Why Dijkstra isn't enough.** Dijkstra (43) finalises the closest node first, assuming nothing found
later can be cheaper. One negative edge breaks that:

```
0 --5--> 1          Dijkstra pops 2 at cost 2 and finalises it.
 \       | -4       But 0 -> 1 -> 2 costs 5 - 4 = 1.
  --2--> 2
```

**Idea: relax every edge, in rounds.** "Relax (u, v, w)" means `dist[v] = min(dist[v], dist[u] + w)`.

> After round i, `dist[v]` is no worse than the cheapest path to v that uses **at most i edges**.

A shortest path that doesn't repeat nodes has at most n - 1 edges, so n - 1 rounds suffice.

**Negative cycles.** If a cycle has negative total weight, you can loop it forever: "shortest" is
undefined. Detection: if a round **n** (one more than needed) still improves something, a negative
cycle is reachable from the source. A negative cycle the source can't reach never changes anything
(`inf + w` is still `inf`), so it is correctly ignored.

**Early exit.** If a whole round changes nothing, nothing will ever change again: stop. In practice
this ends far sooner than n rounds; the tests require it.

Trace on the graph above with edges in order `(0,1,5), (0,2,2), (1,2,-4), (2,3,1)`:

```
start   [0, inf, inf, inf]
round 1 [0, 5, 1, 2]       (0,1): 5   (0,2): 2   (1,2): 5-4=1   (2,3): 1+1=2
round 2 no change -> done
```

## Part 3: cheapest flight with at most k stops

"k stops" = at most **k + 1 flights**. That's exactly what Bellman-Ford's rounds measure: run k + 1
rounds. One catch: the round invariant needs "at most i edges", but relaxing **in place** lets one
round chain several edges (relax `0->1`, then `1->2` uses the new `dist[1]` in the same round). For
plain shortest paths that is harmless (it only speeds things up). With a hop limit it is a bug. Fix:
**read from a copy of the previous round.**

```
flights (0,1,1), (1,2,1), (0,2,5); k = 0 (one flight)
in place: round 1 sets dist[1] = 1 then dist[2] = 2      WRONG (two flights)
with prev: round 1 reads prev = [0, inf, inf]: dist[2] = 5   correct
```

Dijkstra keyed on (cost, node, stops) also works, but needs care to not prune a costlier path with
fewer stops; the k + 1 rounds are simpler and O(k * E).

## Picking a shortest-path algorithm

| Edge weights | Extra constraint | Pick | Cost |
|---|---|---|---|
| all equal (unweighted) | | BFS (10, 28) | O(V + E) |
| 0 or 1 only | | 0-1 BFS with a deque | O(V + E) |
| non-negative | | Dijkstra (43, 44) | O(E log V) |
| any (negative allowed) | detect negative cycles | Bellman-Ford | O(V * E) |
| any | at most k edges | Bellman-Ford, k + 1 rounds with a copy | O(k * E) |
| DAG, any weights | | relax in topological order (41) | O(V + E) |
| all pairs, small V | | Floyd-Warshall | O(V^3) |

## Your task (`exercise.py`)
1. `is_bipartite(n, edges) -> bool`: undirected graph on `0..n-1`; may be disconnected, may contain
   self-loops and duplicates.
2. `bellman_ford(n, edges, src) -> list[float] | None`: directed `(u, v, w)`, any sign. Shortest
   distances from `src` (`math.inf` if unreachable), or `None` if a negative cycle is reachable from
   `src`. Stop early when a round changes nothing.
3. `cheapest_within_k_stops(n, flights, src, dst, k) -> int`: directed `(u, v, price)` with
   `price >= 0`; cheapest cost from `src` to `dst` using at most `k` intermediate stops, or `-1`.
   `src == dst` costs 0.

Examples: `is_bipartite(3, [(0, 1), (1, 2), (2, 0)]) -> False`;
`bellman_ford(4, [(0, 1, 5), (0, 2, 2), (1, 2, -4), (2, 3, 1)], 0) -> [0, 5, 1, 2]`;
`cheapest_within_k_stops(3, [(0, 1, 1), (1, 2, 1), (0, 2, 5)], 0, 2, 0) -> 5`.

The tests include a 200,000-node path, a 3,000-node graph where skipping the early exit is too slow,
and a layered flight network with 6^30 routes (enumerating paths can't finish).

## Interview variants
- **Possible bipartition / is graph bipartite**; **two-team assignment**; **graph coloring with 2
  colors** in a grid (chessboard argument).
- **Cheapest flights within k stops** (this one); **network delay with negative edges**.
- **Currency arbitrage**: weights `-log(rate)`; a negative cycle is a profitable loop.
- **Difference constraints** (`x_v - x_u <= w`): Bellman-Ford from a virtual source solves them or
  reports infeasibility (a negative cycle).

## How this connects
- **10 (graph BFS/DFS)** and **28 (grid shortest path)**: the BFS skeleton the 2-coloring runs on.
- **43 (network delay)** and **44 (cheapest route)**: Dijkstra, the faster choice when weights are
  non-negative and there is no hop limit.
- **41-42 (topological order)**: in a DAG, relaxing edges in topological order gives shortest paths
  in one pass, even with negative weights.
- **11 (union-find)** and **67**: bipartiteness can also be checked with union-find (union each node's
  neighbors together); 66 does directed cycle detection, this one finds *negative* cycles.
- **36-40 (dynamic programming)**: Bellman-Ford *is* a DP: `best[i][v]` = cheapest path to v with at
  most i edges, computed row by row; the `prev` copy is the previous row.
- **29-31 (backtracking)**: brute-force path enumeration is the exponential baseline the layered test
  rules out.
