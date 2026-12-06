# Directed cycles (3-color DFS) and clone a graph

**Why this exists.** "Can this build finish?", "is there a deadlock in these lock waits?", "does
this spreadsheet formula reference itself?": all ask whether a **directed** graph has a cycle, and a
good answer names the cycle so a human can fix it. Kahn's algorithm (exercise 41) says *whether*;
DFS also says *where*. The second half, cloning a graph, is the same skeleton aimed at a different
goal: walk a structure that may loop back on itself without walking forever.

## Why "visited" is not enough

In an undirected graph, reaching a visited node (other than your parent) means a cycle. In a
directed graph it doesn't:

```
0 -> 1 -> 3        DFS(0): 0, 1, 3 ... back to 0, then 2 -> 3: 3 is visited,
 \       ^         but there is no cycle. 3 is finished; nothing below it leads back up.
  -> 2 --/
```

**Three colors** fix this:
- **WHITE**: not discovered yet.
- **GRAY**: discovered, still on the current DFS path (we are inside its call).
- **BLACK**: all its descendants are done.

An edge into a **GRAY** node goes back up the current path: a **back edge**, and the path from that
node down to here plus the edge is the cycle. An edge into a BLACK node is a forward or cross edge:
harmless, and that node never needs revisiting (it is the reason this is O(V + E)).

## Worked trace

Edges `0->1, 1->2, 2->0, 3->1`.

```
push 0 (gray)       path [0]
  push 1 (gray)     path [0, 1]
    push 2 (gray)   path [0, 1, 2]
      2 -> 0: 0 is GRAY at index 0  => cycle = path[0:] = [0, 1, 2]
```

Without the cycle edge `2->0`: 2 finishes (BLACK), 1 finishes, 0 finishes. Then `3` starts a new
DFS; `3->1` hits BLACK and is ignored. No cycle.

## Iterative DFS

The tests use a 100,000-node chain. Python's recursion limit is about 1,000, so keep your own stack.
The trick that keeps it simple: push **(node, iterator over its neighbors)**. Each step, take the next
neighbor of the top node; when the iterator is exhausted, the node is finished: pop it, paint it BLACK.
That reproduces exactly the "enter / leave" moments of the recursive version, which a plain
"pop a node, push all neighbors" stack does not.

```
for s in all nodes: if WHITE: mark GRAY, push (s, iter(adj[s]))
    while stack: v = next(top iterator, None)
        None      -> pop, BLACK
        GRAY v    -> cycle: path from v to the top
        WHITE v   -> GRAY, push (v, iter(adj[v]))
```

## Clone a graph

Given one node of a connected graph (each node has `val` and a list `neighbors`), return a deep copy:
new nodes, same shape. Two traps:
1. **Cycles and shared nodes.** If 1 and 2 both point at 3, the copy must have *one* 3 that both
   point at. Keep a map **original node -> its copy**; create the copy the first time you see the
   node, and reuse it after.
2. **Values are not identities.** Two nodes may share a `val`. Key the map by the node object.

DFS or BFS both work; it is O(V + E) either way. Iterate (the tests use a 50,000-node ring).

## Which tool for "is there a cycle?"

| Graph | Need | Pick |
|---|---|---|
| Directed | yes/no, or a topological order anyway | Kahn's in-degree queue (41) |
| Directed | the cycle itself, or DFS order (post-order) | 3-color DFS (this one) |
| Undirected, static | yes/no | DFS ignoring the parent edge, or union-find |
| Undirected, edges arrive one by one | first edge that closes a cycle | union-find (11, 67) |

## Your task (`exercise.py`)

Nodes are `0..n-1`; `edges` are directed pairs `(u, v)`. Self-loops and duplicate edges may appear.
1. `find_cycle(n, edges) -> list[int] | None`: a directed cycle as a list of distinct nodes
   `[c0, c1, ..., ck]` where each `ci -> c(i+1)` and `ck -> c0` is an edge (a self-loop is `[v]`), or
   `None` if the graph is acyclic. Any cycle is accepted.
2. `has_cycle(n, edges) -> bool`.
3. `clone_graph(node) -> Node | None`: deep copy of the graph reachable from `node` (`None` -> `None`).
   Keep each node's `neighbors` in the same order. `Node` is defined in `exercise.py`.

Examples: `find_cycle(3, [(0, 1), (1, 2), (2, 0)]) -> [0, 1, 2]` (any rotation is fine);
`find_cycle(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) -> None`.

The tests include a 100,000-node chain and a graph where "DFS again from every node" is quadratic.

## Interview variants
- **Course schedule** (can you finish?): `has_cycle` on the prerequisite graph.
- **Find eventual safe states**: nodes that are BLACK and never touched a cycle; the 3-color DFS
  answers it directly (a node is safe iff it finishes without seeing GRAY).
- **Deadlock detection** in a wait-for graph; **detect a cycle in a linked list** is the 1-edge-per-node
  special case (Floyd's two pointers).
- **Copy list with random pointer**: the same old -> new map trick on a linked list.

## How this connects
- **10 (graph BFS/DFS)**: the traversal skeleton; here you add colors and an explicit iterator stack.
- **41 (course order)** and **42 (semesters)**: Kahn's algorithm answers the same yes/no question and
  gives an order; DFS post-order reversed is the other topological sort.
- **11 (union-find)** and **67**: the undirected cycle test, edge by edge.
- **43-44 (Dijkstra)**: shortest paths do not care about cycles of non-negative weight; 69's
  Bellman-Ford is what you use when a cycle could be negative.
- **29-31 (backtracking)**: the GRAY set is exactly backtracking's "currently on the path" state;
  word search (70) marks and unmarks cells the same way.
