import random
import signal
from contextlib import contextmanager

from exercise import count_subarrays


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use prefix sums and a dict, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if sum(nums[i:j + 1]) == k)


def test_examples():
    assert count_subarrays([1, 1, 1], 2) == 2
    assert count_subarrays([3, 4, -2, 5], 7) == 2
    assert count_subarrays([0, 0], 0) == 3
    assert count_subarrays([], 0) == 0
    assert count_subarrays([5], 5) == 1
    assert count_subarrays([1, -1, 1, -1], 0) == 4


def test_random_against_brute_force():
    rng = random.Random(14)
    for _ in range(300):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(0, 14))]
        k = rng.randint(-4, 4)
        assert count_subarrays(nums, k) == brute(nums, k), (nums, k)


def test_large_input():
    rng = random.Random(15)
    nums = [rng.randint(-5, 5) for _ in range(50_000)]
    with time_limit(1.5):
        got = count_subarrays(nums, 3)
    assert got == count_subarrays(nums[:], 3) and got > 0
    with time_limit(1.5):
        assert count_subarrays([0] * 50_000, 0) == 50_000 * 50_001 // 2
