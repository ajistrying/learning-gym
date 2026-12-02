import math
import random
import time

from exercise import UnionFind


def depth(uf, x):
    d = 0
    while uf.parent[x] != x:
        x = uf.parent[x]
        d += 1
    return d


def test_basics():
    uf = UnionFind(5)
    assert uf.count == 5 and not uf.connected(0, 1)
    assert uf.union(0, 1) is True
    assert uf.union(1, 0) is False
    assert uf.union(3, 4)
    assert uf.connected(0, 1) and uf.connected(4, 3) and not uf.connected(1, 3)
    assert uf.count == 3
    uf.union(1, 4)
    assert uf.connected(0, 3) and uf.count == 2
    assert uf.find(2) == 2


def test_union_by_rank_keeps_trees_short():
    n = 4096
    uf = UnionFind(n)
    for i in range(n - 1):
        uf.union(i, i + 1)
    assert uf.count == 1
    assert max(depth(uf, x) for x in range(n)) <= math.log2(n) + 1


def test_path_compression():
    uf = UnionFind(4)
    uf.union(0, 1)
    uf.union(2, 3)
    uf.union(0, 2)
    root = uf.find(0)
    deep = [x for x in range(4) if depth(uf, x) == 2]
    assert deep, "merging two rank-1 trees should leave a node two hops from the root"
    uf.find(deep[0])
    assert uf.parent[deep[0]] == root


def test_against_brute_force():
    rng = random.Random(2)
    n = 60
    uf = UnionFind(n)
    group = list(range(n))
    for _ in range(300):
        a, b = rng.randrange(n), rng.randrange(n)
        merged = uf.union(a, b)
        assert merged == (group[a] != group[b])
        if merged:
            old = group[b]
            group = [group[a] if g == old else g for g in group]
        assert uf.count == len(set(group))
        x, y = rng.randrange(n), rng.randrange(n)
        assert uf.connected(x, y) == (group[x] == group[y])


def test_large_is_fast():
    n = 200_000
    uf = UnionFind(n)
    start = time.perf_counter()
    for i in range(1, n):
        uf.union(i - 1, i)
    assert all(uf.connected(0, i) for i in range(0, n, 7))
    assert time.perf_counter() - start < 2
