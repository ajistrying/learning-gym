import math
import random
import signal
from contextlib import contextmanager

from exercise import shortest_distances, time_to_reach_all


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use a heap, O((V+E) log V)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def bellman_ford(n, edges, src):
    dist = [math.inf] * n
    dist[src] = 0
    for _ in range(n):
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


def test_example():
    edges = [(0, 1, 1), (1, 2, 1), (0, 2, 5)]
    assert shortest_distances(3, edges, 0) == [0, 1, 2]
    assert time_to_reach_all(3, edges, 0) == 2


def test_unreachable():
    edges = [(0, 1, 4)]
    assert shortest_distances(3, edges, 0) == [0, 4, math.inf]
    assert time_to_reach_all(3, edges, 0) == -1
    assert time_to_reach_all(2, edges, 1) == -1
    assert time_to_reach_all(1, [], 0) == 0


def test_parallel_edges_zero_weights_and_cycles():
    edges = [(0, 1, 9), (0, 1, 3), (1, 2, 0), (2, 0, 1), (2, 3, 2), (3, 1, 0)]
    assert shortest_distances(4, edges, 0) == [0, 3, 3, 5]
    assert shortest_distances(4, edges, 3) == [1, 0, 0, 0]


def test_random_against_bellman_ford():
    rng = random.Random(36)
    for _ in range(100):
        n = rng.randint(1, 10)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 30))]
        src = rng.randrange(n)
        assert shortest_distances(n, edges, src) == bellman_ford(n, edges, src)


def test_large_graph():
    rng = random.Random(37)
    n, m = 30_000, 150_000
    edges = [(i, i + 1, 1000) for i in range(n - 1)]
    edges += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 1000)) for _ in range(m)]
    with time_limit(2):
        dist = shortest_distances(n, edges, 0)
    assert dist[0] == 0 and all(d < math.inf for d in dist)
    assert all(dist[v] <= dist[u] + w for u, v, w in edges[:5000])
