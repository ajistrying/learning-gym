import random
import signal
from contextlib import contextmanager
from itertools import combinations

from exercise import max_non_overlapping, min_arrows


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: sort once, then one O(n) sweep")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_max(intervals):
    for k in range(len(intervals), 0, -1):
        for pick in combinations(sorted(intervals), k):
            if all(pick[i][1] <= pick[i + 1][0] for i in range(k - 1)):
                return k
    return 0


def brute_arrows(balloons):
    xs = sorted({e for _, e in balloons})
    for k in range(len(xs) + 1):
        for shots in combinations(xs, k):
            if all(any(s <= x <= e for x in shots) for s, e in balloons):
                return k


def test_max_examples():
    assert max_non_overlapping([(1, 2), (2, 3), (3, 4), (1, 3)]) == 3
    assert max_non_overlapping([(1, 2), (1, 2), (1, 2)]) == 1
    assert max_non_overlapping([(1, 2), (2, 3)]) == 2  # touching is fine (half-open)
    assert max_non_overlapping([]) == 0
    assert max_non_overlapping([(5, 9)]) == 1


def test_max_beats_the_tempting_wrong_greedies():
    assert max_non_overlapping([(1, 10), (2, 3), (4, 5)]) == 2  # earliest START picks (1,10) first: 1
    assert max_non_overlapping([(1, 5), (4, 7), (6, 10)]) == 2  # SHORTEST picks (4,7) first: 1
    assert max_non_overlapping([(1, 4), (4, 7), (7, 10), (3, 5), (6, 8), (2, 3), (2, 3), (9, 11), (9, 11)]) == 4
    # fewest conflicts first fails on a classic 11-interval layout; earliest finish never does
    layout = [(0, 2), (1, 3), (1, 3), (1, 3), (2, 4), (3, 5), (4, 6), (5, 7), (5, 7), (5, 7), (6, 8)]
    assert max_non_overlapping(layout) == brute_max(layout) == 4


def test_arrows_examples():
    assert min_arrows([(10, 16), (2, 8), (1, 6), (7, 12)]) == 2
    assert min_arrows([(1, 2), (3, 4), (5, 6), (7, 8)]) == 4
    assert min_arrows([(1, 2), (2, 3), (3, 4), (4, 5)]) == 2  # closed: touching balloons share a point
    assert min_arrows([]) == 0
    assert min_arrows([(3, 3)]) == 1
    assert min_arrows([(1, 10), (2, 3), (4, 5)]) == 2
    assert min_arrows([(-2**31, 2**31 - 1), (0, 0)]) == 1


def test_does_not_mutate():
    data = [(3, 4), (1, 2), (2, 5)]
    max_non_overlapping(data)
    min_arrows(data)
    assert data == [(3, 4), (1, 2), (2, 5)]


def test_random_against_brute_force():
    rng = random.Random(57)
    for _ in range(300):
        iv = []
        for _ in range(rng.randint(0, 8)):
            s = rng.randint(0, 15)
            iv.append((s, s + rng.randint(1, 6)))
        assert max_non_overlapping(iv) == brute_max(iv), iv
        balloons = [(s, e - 1) for s, e in iv]  # allows zero-width balloons
        assert min_arrows(balloons) == brute_arrows(balloons), balloons


def test_large_inputs():
    rng = random.Random(58)
    n = 100_000
    iv = []
    for _ in range(n):
        s = rng.randint(0, 10**9)
        iv.append((s, s + rng.randint(1, 10**4)))
    with time_limit(1.5):
        a = max_non_overlapping(iv)
        b = min_arrows(iv)
    assert 0 < a <= n and 0 < b <= n
    chain = [(i, i + 1) for i in range(n)]  # all touching
    with time_limit(1.5):
        assert max_non_overlapping(chain) == n
        assert min_arrows(chain) == n // 2
    nested = [(i, 2 * n - i) for i in range(n)]  # every pair overlaps
    with time_limit(1.5):
        assert max_non_overlapping(nested) == 1
        assert min_arrows(nested) == 1
