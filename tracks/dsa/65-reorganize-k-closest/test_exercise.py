import random
import signal
from collections import Counter
from contextlib import contextmanager

from exercise import k_closest, reorganize


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: let a heap pick the next item, O(n log k)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def possible(s):
    return not s or max(Counter(s).values()) <= (len(s) + 1) // 2


def check_reorganized(s, out):
    if not possible(s):
        assert out == "", (s, out)
        return
    assert Counter(out) == Counter(s), (s, out)
    assert all(a != b for a, b in zip(out, out[1:])), (s, out)


def expected_closest(points, k):
    return sorted(points, key=lambda p: (p[0] ** 2 + p[1] ** 2, p))[:k]


def test_reorganize_examples():
    check_reorganized("aab", reorganize("aab"))
    assert reorganize("aab") == "aba"
    assert reorganize("aaab") == ""
    assert reorganize("") == ""
    assert reorganize("z") == "z"
    assert reorganize("zz") == ""
    for s in ["aaabbc", "aabbcc", "vvvlo", "abcabcabc", "aaabb"]:
        check_reorganized(s, reorganize(s))


def test_reorganize_random():
    rng = random.Random(71)
    for _ in range(400):
        s = "".join(rng.choice("aaabcd") for _ in range(rng.randint(0, 14)))
        check_reorganized(s, reorganize(s))


def test_k_closest_examples():
    assert k_closest([(1, 3), (-2, 2)], 1) == [(-2, 2)]
    assert k_closest([(3, 3), (5, -1), (-2, 4)], 2) == [(3, 3), (-2, 4)]
    assert k_closest([(1, 0), (0, 1), (-1, 0), (0, -1)], 2) == [(-1, 0), (0, -1)]
    assert k_closest([(0, 0)], 1) == [(0, 0)]
    assert k_closest([(2, 2), (1, 1)], 5) == [(1, 1), (2, 2)]


def test_k_closest_random():
    rng = random.Random(72)
    for _ in range(300):
        pts = [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(rng.randint(1, 20))]
        k = rng.randint(1, len(pts))
        assert k_closest(pts, k) == expected_closest(pts, k), (pts, k)


def test_large_inputs():
    n = 100_000
    rng = random.Random(73)
    s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    with time_limit(1.5):
        out = reorganize(s)
    check_reorganized(s, out)
    tight = "a" * (n // 2) + "b" * (n // 4) + "c" * (n // 4)
    with time_limit(1.5):
        out = reorganize(tight)
    check_reorganized(tight, out)
    with time_limit(1.5):
        assert reorganize("a" * (n // 2 + 2) + "b" * (n // 2 - 1)) == ""
    pts = [(rng.randint(-10**6, 10**6), rng.randint(-10**6, 10**6)) for _ in range(200_000)]
    with time_limit(1.5):
        got = k_closest(pts, 100)
    assert got == expected_closest(pts, 100)
