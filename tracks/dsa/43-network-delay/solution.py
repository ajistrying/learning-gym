import heapq
import math


def shortest_distances(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float]:
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
    dist = [math.inf] * n
    dist[src] = 0
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return dist


def time_to_reach_all(n: int, edges: list[tuple[int, int, float]], src: int) -> float:
    worst = max(shortest_distances(n, edges, src))
    return -1 if worst == math.inf else worst
