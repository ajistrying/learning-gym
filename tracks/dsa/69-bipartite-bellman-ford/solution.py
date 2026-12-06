import math
from collections import deque


def is_bipartite(n: int, edges: list[tuple[int, int]]) -> bool:
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color = [-1] * n
    for s in range(n):
        if color[s] != -1:
            continue
        color[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if color[v] == -1:
                    color[v] = 1 - color[u]
                    queue.append(v)
                elif color[v] == color[u]:
                    return False
    return True


def bellman_ford(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float] | None:
    dist = [math.inf] * n
    dist[src] = 0
    for _ in range(n):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            return dist
    return None  # still improving after n rounds: a reachable negative cycle


def cheapest_within_k_stops(n: int, flights: list[tuple[int, int, int]], src: int, dst: int, k: int) -> int:
    dist = [math.inf] * n
    dist[src] = 0
    for _ in range(k + 1):
        prev = dist[:]  # read last round's values so each round adds at most one edge
        for u, v, w in flights:
            if prev[u] + w < dist[v]:
                dist[v] = prev[u] + w
        if dist == prev:
            break
    return -1 if dist[dst] == math.inf else dist[dst]
