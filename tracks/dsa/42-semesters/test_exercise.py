import random
import time
from functools import cache

from exercise import min_semesters

LESSON = [(1, 0), (2, 0), (3, 1), (3, 2), (4, 3)]


def longest_chain(n, prereqs):
    needs = [[] for _ in range(n)]
    for c, p in prereqs:
        needs[c].append(p)

    @cache
    def depth(c):
        return 1 + max((depth(p) for p in needs[c]), default=0)
    return max((depth(c) for c in range(n)), default=0)


def test_examples():
    assert min_semesters(6, LESSON) == 4
    assert min_semesters(3, []) == 1
    assert min_semesters(2, [(0, 1), (1, 0)]) == -1
    assert min_semesters(0, []) == 0
    assert min_semesters(1, [(0, 0)]) == -1


def test_duplicate_edges():
    assert min_semesters(3, [(1, 0), (1, 0), (2, 1)]) == 3


def test_random_dags_match_longest_chain():
    rng = random.Random(35)
    for _ in range(150):
        n = rng.randint(1, 12)
        prereqs = [(b, a) for _ in range(rng.randint(0, 20))
                   for a, b in [sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)] if a != b]
        assert min_semesters(n, prereqs) == longest_chain(n, prereqs), (n, prereqs)


def test_large():
    n = 100_000
    prereqs = [(i, i - 1) for i in range(1, n, 2)] + [(i, i // 2) for i in range(2, n, 3)]
    start = time.perf_counter()
    got = min_semesters(n, prereqs)
    assert time.perf_counter() - start < 1.5
    assert got >= 2
