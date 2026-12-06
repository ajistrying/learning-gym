import math
import random
import signal
from contextlib import contextmanager
from itertools import product

from exercise import bellman_ford, cheapest_within_k_stops, is_bipartite


@contextmanager
def time_limit(seconds, why):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: {why}")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


# --- bipartite -------------------------------------------------------------

def brute_bipartite(n, edges):
    return any(all(c[u] != c[v] for u, v in edges) for c in product((0, 1), repeat=n))


def test_bipartite_examples():
    assert is_bipartite(4, [(0, 1), (1, 2), (2, 3), (3, 0)])        # even cycle
    assert not is_bipartite(3, [(0, 1), (1, 2), (2, 0)])            # triangle
    assert is_bipartite(0, []) and is_bipartite(3, [])


def test_bipartite_self_loop_and_duplicates():
    assert not is_bipartite(2, [(1, 1)])
    assert is_bipartite(2, [(0, 1), (1, 0), (0, 1)])


def test_bipartite_odd_cycle_in_a_later_component():
    edges = [(0, 1), (2, 3), (4, 5), (5, 6), (6, 7), (7, 8), (8, 4)]
    assert not is_bipartite(9, edges)
    assert is_bipartite(9, edges[:-1])


def test_bipartite_random_against_brute_force():
    rng = random.Random(69)
    for _ in range(300):
        n = rng.randint(1, 9)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))]
        assert is_bipartite(n, edges) == brute_bipartite(n, edges), (n, edges)


def test_bipartite_long_path_and_long_odd_cycle():
    n = 200_001
    path = [(i, i + 1) for i in range(n - 1)]
    random.Random(1).shuffle(path)
    with time_limit(2, "one BFS 2-coloring, O(V + E), with a queue (no recursion)"):
        assert is_bipartite(n, path)
        assert not is_bipartite(n, path + [(n - 1, 0)])  # n is odd: an odd cycle


# --- bellman_ford ----------------------------------------------------------

def reference_bf(n, edges, src):
    dist = [math.inf] * n
    dist[src] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            return None
    return dist


def test_bf_negative_edge_beats_dijkstra():
    # Dijkstra settles 2 at cost 2 and never revisits it.
    edges = [(0, 1, 5), (0, 2, 2), (1, 2, -4), (2, 3, 1)]
    assert bellman_ford(4, edges, 0) == [0, 5, 1, 2]


def test_bf_unreachable_and_single_node():
    assert bellman_ford(3, [(1, 2, -1)], 0) == [0, math.inf, math.inf]
    assert bellman_ford(1, [], 0) == [0]


def test_bf_negative_cycle_reachable():
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -1), (2, 1, -1)], 0) is None
    assert bellman_ford(2, [(0, 1, 3), (1, 1, -1)], 0) is None  # negative self-loop


def test_bf_negative_cycle_not_reachable_is_ignored():
    edges = [(0, 1, 2), (2, 3, -5), (3, 2, 1)]
    assert bellman_ford(4, edges, 0) == [0, 2, math.inf, math.inf]


def test_bf_zero_cycle_is_fine():
    assert bellman_ford(3, [(0, 1, 1), (1, 2, -2), (2, 1, 2)], 0) == [0, 1, -1]


def test_bf_random_against_reference():
    rng = random.Random(70)
    for _ in range(300):
        n = rng.randint(1, 8)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(-4, 10)) for _ in range(rng.randint(0, 14))]
        src = rng.randrange(n)
        assert bellman_ford(n, edges, src) == reference_bf(n, edges, src), (n, edges, src)


def test_bf_stops_early_when_nothing_changes():
    # V * E = 3000 * 15000 relaxations without the early exit: too slow.
    rng = random.Random(71)
    n = 3000
    edges = [(rng.randrange(i), i, rng.randint(0, 50)) for i in range(1, n)]
    edges += [(rng.randrange(n), rng.randrange(n), rng.randint(-2, 50)) for _ in range(12_000)]
    edges.sort(key=lambda e: e[0])  # mostly "forward" order, so a few rounds settle everything
    with time_limit(2, "stop as soon as a full round changes nothing"):
        got = bellman_ford(n, edges, 0)
    assert got is not None and got[0] <= 0
    assert all(got[v] <= got[u] + w for u, v, w in edges)


# --- cheapest_within_k_stops -----------------------------------------------

def brute_k_stops(n, flights, src, dst, k):
    best = math.inf

    def go(u, cost, edges_used):
        nonlocal best
        if u == dst:
            best = min(best, cost)
        if edges_used == k + 1:
            return
        for a, b, w in flights:
            if a == u:
                go(b, cost + w, edges_used + 1)
    go(src, 0, 0)
    return -1 if best == math.inf else best


def test_k_stops_examples():
    flights = [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)]
    assert cheapest_within_k_stops(4, flights, 0, 3, 1) == 700
    assert cheapest_within_k_stops(4, flights, 0, 3, 2) == 400
    assert cheapest_within_k_stops(4, flights, 0, 3, 0) == -1


def test_k_stops_must_not_chain_edges_inside_one_round():
    # Relaxing in place lets 0 -> 1 -> 2 sneak into the "0 stops" round.
    flights = [(0, 1, 1), (1, 2, 1), (0, 2, 5)]
    assert cheapest_within_k_stops(3, flights, 0, 2, 0) == 5
    assert cheapest_within_k_stops(3, flights, 0, 2, 1) == 2


def test_k_stops_src_is_dst_and_unreachable():
    assert cheapest_within_k_stops(3, [(0, 1, 5)], 1, 1, 0) == 0
    assert cheapest_within_k_stops(3, [(0, 1, 5)], 1, 0, 5) == -1


def test_k_stops_parallel_flights_and_cycles():
    flights = [(0, 1, 9), (0, 1, 4), (1, 0, 1), (1, 2, 3), (2, 1, 1)]
    assert cheapest_within_k_stops(3, flights, 0, 2, 1) == 7


def test_k_stops_random_against_brute_force():
    rng = random.Random(72)
    for _ in range(200):
        n = rng.randint(2, 6)
        flights = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 10))]
        src, dst, k = rng.randrange(n), rng.randrange(n), rng.randint(0, 4)
        assert cheapest_within_k_stops(n, flights, src, dst, k) == brute_k_stops(n, flights, src, dst, k), \
            (n, flights, src, dst, k)


def test_k_stops_layered_graph_explodes_for_path_enumeration():
    # 30 layers of 6 cities, every city flies to every city of the next layer: 6^30 routes.
    rng = random.Random(73)
    layers, width = 30, 6
    n = layers * width + 2
    src, dst = n - 2, n - 1
    flights = [(src, c, rng.randint(1, 9)) for c in range(width)]
    for layer in range(layers - 1):
        for a in range(width):
            for b in range(width):
                flights.append((layer * width + a, (layer + 1) * width + b, rng.randint(1, 9)))
    flights += [((layers - 1) * width + c, dst, rng.randint(1, 9)) for c in range(width)]
    with time_limit(2, "k + 1 rounds of Bellman-Ford over the edge list, O(k * E)"):
        assert cheapest_within_k_stops(n, flights, src, dst, layers - 1) == -1  # needs `layers` stops
        got = cheapest_within_k_stops(n, flights, src, dst, layers + 5)
    assert got == bellman_ford(n, flights, src)[dst]
