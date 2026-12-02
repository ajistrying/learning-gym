import random
import signal
from collections import Counter
from contextlib import contextmanager

from exercise import kth_largest, top_k_frequent


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: keep a heap of size k")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def test_kth_largest_examples():
    assert kth_largest([5, 1, 9, 3, 7, 8], 3) == 7
    assert kth_largest([3, 3, 1], 2) == 3
    assert kth_largest([4], 1) == 4
    assert kth_largest([-1, -5, -3], 3) == -5


def test_kth_largest_random():
    rng = random.Random(20)
    for _ in range(200):
        nums = [rng.randint(-50, 50) for _ in range(rng.randint(1, 30))]
        k = rng.randint(1, len(nums))
        assert kth_largest(nums, k) == sorted(nums, reverse=True)[k - 1]


def test_top_k_examples():
    assert top_k_frequent(["b", "a", "c", "b", "a", "d"], 3) == ["a", "b", "c"]
    assert top_k_frequent(["x", "y", "x"], 1) == ["x"]
    assert top_k_frequent(["x", "y"], 5) == ["x", "y"]
    assert top_k_frequent([], 2) == []


def test_top_k_tie_breaking():
    words = ["pear"] * 3 + ["apple"] * 3 + ["fig"] * 2 + ["kiwi"] * 2 + ["date"]
    assert top_k_frequent(words, 4) == ["apple", "pear", "fig", "kiwi"]


def test_large_inputs():
    rng = random.Random(21)
    nums = [rng.randint(0, 10**9) for _ in range(300_000)]
    with time_limit(2):
        assert kth_largest(nums, 50) == sorted(nums)[-50]
    words = [f"w{int(rng.paretovariate(1.2))}" for _ in range(200_000)]
    counts = Counter(words)
    expected = sorted(counts, key=lambda w: (-counts[w], w))[:10]
    with time_limit(2):
        assert top_k_frequent(words, 10) == expected
