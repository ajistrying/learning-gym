import random
import signal
from contextlib import contextmanager

from exercise import shortest_at_least


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use a sliding window, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(nums, target):
    best = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            if s >= target:
                best = j - i + 1 if not best else min(best, j - i + 1)
                break
    return best


def test_examples():
    assert shortest_at_least([2, 3, 1, 2, 4, 3], 7) == 2
    assert shortest_at_least([1, 4, 4], 4) == 1
    assert shortest_at_least([1, 1, 1], 11) == 0
    assert shortest_at_least([], 1) == 0
    assert shortest_at_least([1, 1, 1], 3) == 3


def test_random_against_brute_force():
    rng = random.Random(13)
    for _ in range(300):
        nums = [rng.randint(1, 9) for _ in range(rng.randint(0, 15))]
        target = rng.randint(1, 40)
        assert shortest_at_least(nums, target) == brute(nums, target), (nums, target)


def test_large_input_is_linear():
    nums = [1] * 100_000
    nums[60_000] = 1000
    with time_limit(1.5):
        assert shortest_at_least(nums, 1005) == 6
        assert shortest_at_least(nums, 50_000) == 49_001
        assert shortest_at_least(nums, 10**9) == 0
