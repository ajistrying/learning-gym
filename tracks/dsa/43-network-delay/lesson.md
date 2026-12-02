# Dijkstra: how long until everyone hears?

**Why this pattern exists.** Roads have lengths, network links have latencies, flights have prices.
"Fewest edges" (BFS) is no longer "cheapest". **Dijkstra's algorithm** finds the cheapest path from a
source to every node, provided no edge weight is negative.

**Idea: settle nodes in order of distance.** Keep a min-heap of `(distance_so_far, node)`. Repeatedly
pop the closest unsettled node. Because all weights are `>= 0`, nothing found later can offer a
cheaper route to it, so its distance is final. Then **relax** its outgoing edges: if going through it
improves a neighbor's best-known distance, record that and push the neighbor.

```
     A --1--> B --1--> C
      \                ^
       -------5--------/
pop A(0): B=1, C=5   pop B(1): C=min(5, 2)=2   pop C(2) ... C's stale (5, C) is skipped later
```

**Lazy deletion.** Python's `heapq` cannot lower a key in place. Just push the better `(d, node)`
again. When you pop an entry whose `d` is larger than the recorded distance, it is stale: skip it.

```
dist = {src: 0}; heap = [(0, src)]
while heap:
    d, u = heappop(heap)
    if d > dist[u]: continue           # stale
    for v, w in graph[u]:
        if d + w < dist.get(v, inf):
            dist[v] = d + w; heappush(heap, (d + w, v))
```

**Negative weights break it** (a node "settled" early could later be reached more cheaply). For those,
use Bellman-Ford.

**This problem.** A message starts at one node and travels along directed links with given delays,
all in parallel. Everyone has heard it when the *farthest* node (by shortest path) receives it: the
answer is the maximum of the shortest distances.

## Your task (`exercise.py`)
Nodes are `0..n-1`. `edges` are directed `(u, v, w)` with `w >= 0`; parallel edges may exist.
1. `shortest_distances(n, edges, src) -> list[float]`: shortest distance from `src` to each node,
   `math.inf` if unreachable.
2. `time_to_reach_all(n, edges, src) -> float`: the time until every node has received the message, or
   `-1` if some node never does.

Example: `edges = [(0, 1, 1), (1, 2, 1), (0, 2, 5)]` -> distances `[0, 1, 2]`, time `2`.
