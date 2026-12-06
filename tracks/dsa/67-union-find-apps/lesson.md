# Union-find in action: components, redundant edge, accounts merge

**Why this exists.** You built union-find in exercise 11. In interviews it rarely appears by name;
it hides behind "how many groups?", "which link was unnecessary?", "these records refer to the same
person". The skill is spotting that the question is about **groups that only ever merge**, then
mapping the problem's objects to the integers `0..n-1` that union-find wants.

## The one fact that drives all three

`union(a, b)` either merges two different groups (returns True) or finds them already together
(returns False). So:
- **components** = n minus the number of successful unions;
- an edge whose union fails **closes a cycle**;
- after all unions, `find(x)` names x's group, so "group by root" collects the answer.

## 1. Number of connected components

```
n = 5, edges (0,1) (1,2) (3,4)
start 5 groups: {0}{1}{2}{3}{4}
(0,1) merge -> 4    (1,2) merge -> 3    (3,4) merge -> 2
```

Self-loops and repeated edges are failed unions: they change nothing. (DFS from each unvisited node
gives the same count; see the table below.)

## 2. Redundant connection

A tree on nodes `1..n` plus one extra edge, so exactly one cycle. Return the edge to remove; if
several work, the one that appears **last** in the input.

Process the edges in order. Before the first failing union the edges so far form a forest; the first
edge whose endpoints are already connected closes the only cycle. Every other cycle edge appeared
earlier, so it is also the *last* cycle edge in the input. One pass, no "remove and re-check".

```
(1,2) ok   (2,3) ok   (1,5) ok   (3,4) ok   (4,2): find(4) == find(2) -> answer (4, 2)
```

## 3. Accounts merge

Each account is `[name, email, email, ...]`. Two accounts belong to the same person if they share
any email (directly or through a chain). Names are not unique: two "John"s with no common email are
two people.

**Map things to ids.** Use the account index as the union-find element. Keep `owner[email]` = the
first account that listed it. For every email of account `i`: if it has an owner, `union(i, owner)`.

```
0: John a b      owner a->0, b->0
1: John b c      b owned by 0: union(1, 0); owner c->1
2: Mary m        owner m->2
groups by find(owner[email]): {0: [a, b, c], 2: [m]}
-> [["John", "a", "b", "c"], ["Mary", "m"]]
```

Alternatives: make the emails themselves the elements (map each to an id), or build an email graph
and DFS it. Same complexity; the account-index version needs the fewest ids.

## Complexity
With path compression and union by size/rank, each operation is O(alpha(n)), effectively constant.
Components: O(V + E). Redundant connection: O(E). Accounts merge: O(E alpha) + sorting the emails.

## Picking the tool for connectivity

| Situation | Pick | Why |
|---|---|---|
| Static graph, one question | DFS/BFS (10, 27) | linear, no extra structure |
| Edges arrive over time, queries in between | union-find | each merge/query ~O(1) |
| "First edge that creates a cycle" | union-find | a failed union is exactly that |
| Need shortest paths, not just "connected?" | BFS / Dijkstra (28, 43) | union-find forgets paths |
| Edges get deleted | neither directly | offline tricks, or rebuild |

## Your task (`exercise.py`)
Write a small `DSU` class (path compression + union by size or rank; no recursion), then:
1. `count_components(n, edges) -> int`: undirected graph on `0..n-1`; self-loops and duplicates may appear.
2. `redundant_connection(edges) -> tuple[int, int]`: nodes are `1..n` where `n = len(edges)`; the graph
   is a tree plus one edge. Return the edge (as given) that appears last in the input among those whose
   removal leaves a tree.
3. `accounts_merge(accounts) -> list[list[str]]`: each output account is `[name, *emails sorted]`,
   each email once; the accounts themselves may come in any order.

Examples: `count_components(5, [(0, 1), (1, 2), (3, 4)]) -> 2`;
`redundant_connection([(1, 2), (1, 3), (2, 3)]) -> (2, 3)`.

The tests include 200,000 nodes, a 60,000-edge tree whose cycle is in its first three edges, and
30,000 accounts chained through shared emails.

## Interview variants
- **Graph valid tree**: n - 1 edges and no failed union.
- **Number of islands II** (land appears cell by cell): union with land neighbors, report the count each step.
- **Similar string groups**, **sentence similarity**, **satisfiability of equality equations**
  (`a==b` unions first, then check every `a!=b`).
- **Redundant connection II** (directed): also handle a node with two parents.

## How this connects
- **11 (union-find)**: the structure itself; this is where it pays off.
- **10 (graph BFS/DFS)** and **27 (islands)**: the traversal way to count components.
- **68 (minimum spanning tree)**: Kruskal is "sort edges, keep each one whose union succeeds".
- **66**: cycle detection in directed graphs needs DFS colors; union-find only handles undirected cycles.
- **41-44**: ordering and shortest-path questions, where union-find is the wrong tool.
- **09 (trie)** and **29-31**: other ways to group things (by prefix, by choice).
