import inspect
import io
import random
import re
import signal
import tokenize
from contextlib import contextmanager
from itertools import combinations

import pytest

import exercise
from exercise import kruskal, min_cost_connect_points, prim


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


def code_only(src):
    """The source without comments and strings, so a mention in a comment is fine."""
    skip = (tokenize.COMMENT, tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING))
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip)


def brute_mst(n, edges):
    """Try every (n-1)-subset of edges: only for tiny graphs."""
    if n <= 1:
        return 0
    best = None
    for subset in combinations(edges, n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for u, v, _ in subset:
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
        if ok:
            cost = sum(w for _, _, w in subset)
            best = cost if best is None else min(best, cost)
    return best


BOTH = pytest.mark.parametrize("mst", [kruskal, prim], ids=["kruskal", "prim"])


def test_kruskal_sorts_and_prim_uses_a_heap():
    assert re.search(r"\bsort(ed)?\b", code_only(inspect.getsource(exercise.kruskal))), "Kruskal sorts the edges"
    assert re.search(r"\bheap(q|push|pop)\b", code_only(inspect.getsource(exercise.prim))), "Prim grows from a heap"


@BOTH
def test_example(mst):
    edges = [(0, 1, 4), (0, 2, 1), (1, 2, 2), (1, 3, 5), (2, 3, 8)]
    assert mst(4, edges) == 8  # 0-2 (1), 2-1 (2), 1-3 (5)


@BOTH
def test_trivial_sizes(mst):
    assert mst(0, []) == 0
    assert mst(1, []) == 0
    assert mst(2, [(0, 1, 7)]) == 7


@BOTH
def test_disconnected_returns_none(mst):
    assert mst(2, []) is None
    assert mst(4, [(0, 1, 1), (2, 3, 1)]) is None
    assert mst(3, [(0, 1, 1), (1, 0, 2), (2, 2, 0)]) is None


@BOTH
def test_self_loops_parallel_edges_negative_and_zero_weights(mst):
    edges = [(0, 0, -100), (0, 1, 5), (1, 0, 2), (1, 2, -3), (2, 0, 0), (2, 2, -9)]
    assert mst(3, edges) == -3  # self-loops never count; 1-2 (-3) + 2-0 (0)


@BOTH
def test_random_against_brute_force(mst):
    rng = random.Random(68)
    for _ in range(150):
        n = rng.randint(1, 6)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(-5, 20)) for _ in range(rng.randint(0, 9))]
        assert mst(n, edges) == brute_mst(n, edges), (n, edges)


@BOTH
def test_large_sparse_graph(mst):
    # O(V^2) Prim or Kruskal with a BFS connectivity check per edge is far too slow here.
    rng = random.Random(69)
    n = 60_000
    edges = [(i, rng.randrange(i), rng.randint(1, 10**6)) for i in range(1, n)]
    edges += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 10**6)) for _ in range(140_000)]
    with time_limit(2.5, "O(E log E): sorted edges + union-find, or a heap of frontier edges"):
        got = mst(n, edges)
    assert got == kruskal_reference(n, edges)


def kruskal_reference(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    total = used = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            used += 1
    return total if used == n - 1 else None


def test_points_examples():
    assert min_cost_connect_points([(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]) == 20
    assert min_cost_connect_points([(3, 12), (-2, 5), (-4, 1)]) == 18
    assert min_cost_connect_points([(1, 1)]) == 0
    assert min_cost_connect_points([]) == 0


def test_points_duplicates_cost_nothing():
    assert min_cost_connect_points([(0, 0), (0, 0), (1, 1), (1, 1)]) == 2


def test_points_random_against_kruskal():
    rng = random.Random(70)
    for _ in range(40):
        pts = [(rng.randint(-50, 50), rng.randint(-50, 50)) for _ in range(rng.randint(1, 25))]
        edges = [(i, j, abs(a[0] - b[0]) + abs(a[1] - b[1]))
                 for (i, a), (j, b) in combinations(enumerate(pts), 2)]
        assert min_cost_connect_points(pts) == kruskal_reference(len(pts), edges)


def test_points_large():
    rng = random.Random(71)
    pts = [(rng.randint(-10**6, 10**6), rng.randint(-10**6, 10**6)) for _ in range(1000)]
    with time_limit(3, "a complete graph has V^2/2 edges: Prim over the points, O(V^2)"):
        got = min_cost_connect_points(pts)
    edges = [(i, j, abs(a[0] - b[0]) + abs(a[1] - b[1]))
             for (i, a), (j, b) in combinations(enumerate(pts[:300]), 2)]
    assert min_cost_connect_points(pts[:300]) == kruskal_reference(300, edges)
    assert isinstance(got, int) and got > 0
