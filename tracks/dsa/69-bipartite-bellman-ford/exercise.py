import math
from collections import deque


def is_bipartite(n: int, edges: list[tuple[int, int]]) -> bool:
    raise NotImplementedError


def bellman_ford(n: int, edges: list[tuple[int, int, float]], src: int) -> list[float] | None:
    raise NotImplementedError


def cheapest_within_k_stops(n: int, flights: list[tuple[int, int, int]], src: int, dst: int, k: int) -> int:
    raise NotImplementedError
