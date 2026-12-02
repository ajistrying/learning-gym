# Cheapest route with the path itself

**Why this pattern exists.** Distances alone rarely satisfy a user: a navigation app has to show the
**route**. Any shortest-path algorithm can produce it with one extra map: whenever you improve a node's
distance, remember **which node you came from**. Those `prev` links form a tree of cheapest routes
rooted at the start.

```
        A --2--> B --3--> D
        |                 ^
        1                 |
        v                 |
        C -------3--------+

prev: B<-A, C<-A, D<-C     (via B costs 5, via C costs 4)
route to D: D -> C -> A, reversed: A, C, D   cost 4
```

**Rebuilding the route:** start at the goal, follow `prev` until you reach the start, then reverse.
O(length of the path).

**Early exit.** In Dijkstra a node's distance is final when it is **popped**. So when the goal is
popped you can stop: everything still in the heap is at least as far away. (Stopping when the goal is
first *pushed* is a bug: a cheaper route might still show up.)

**Named nodes.** Real graphs use names, not `0..n-1`. Use dicts for `dist` and `prev`, and treat nodes
missing from the graph's keys as having no outgoing edges (they may still appear as destinations).

**Ties.** If two routes cost the same, any one of them is a correct answer. Heaps compare tuples
element by element, so `(cost, node_name)` works when names are comparable strings.

## Your task (`exercise.py`)
`cheapest_route(graph, start, goal) -> tuple[int, list[str]] | None`
- `graph` maps a node name to a list of `(neighbor, cost)` pairs, directed, costs `>= 0`. A node can
  appear only as a neighbor (no key of its own).
- Return `(total_cost, [start, ..., goal])` for a cheapest route, or `None` if `goal` is unreachable.
  If `start == goal`, return `(0, [start])`.
- Stop as soon as the goal's distance is final.

Example: `{"A": [("B", 2), ("C", 1)], "B": [("D", 2)], "C": [("D", 3)]}`, A to D -> `(4, ["A", "B", "D"])`
or `(4, ["A", "C", "D"])`.
