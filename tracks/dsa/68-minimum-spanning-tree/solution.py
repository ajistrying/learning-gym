import heapq


def kruskal(n: int, edges: list[tuple[int, int, int]]) -> int | None:
    parent = list(range(n))

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    total, used = 0, 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            used += 1
    return total if used == max(n - 1, 0) else None


def prim(n: int, edges: list[tuple[int, int, int]]) -> int | None:
    if n == 0:
        return 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((w, v))
        adj[v].append((w, u))
    in_tree = [False] * n
    heap = [(0, 0)]
    total = added = 0
    while heap and added < n:
        w, u = heapq.heappop(heap)
        if in_tree[u]:
            continue
        in_tree[u] = True
        total += w
        added += 1
        for edge in adj[u]:
            if not in_tree[edge[1]]:
                heapq.heappush(heap, edge)
    return total if added == n else None


def min_cost_connect_points(points: list[tuple[int, int]]) -> int:
    # Complete graph: array-based Prim, O(V^2), no edge list at all.
    n = len(points)
    best = [float("inf")] * n
    in_tree = [False] * n
    if n:
        best[0] = 0
    total = 0
    for _ in range(n):
        u = min((i for i in range(n) if not in_tree[i]), key=best.__getitem__)
        in_tree[u] = True
        total += best[u]
        ux, uy = points[u]
        for v in range(n):
            if not in_tree[v]:
                d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                if d < best[v]:
                    best[v] = d
    return total
