import itertools
import random
import signal
from contextlib import contextmanager

from exercise import three_sum_zero


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: aim for O(n^2)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(nums):
    return sorted({tuple(sorted(t)) for t in itertools.combinations(nums, 3) if sum(t) == 0})


def test_examples():
    assert three_sum_zero([-1, 0, 1, 2, -1, -4]) == [(-1, -1, 2), (-1, 0, 1)]
    assert three_sum_zero([0, 0, 0, 0]) == [(0, 0, 0)]
    assert three_sum_zero([1, 2, -2]) == []
    assert three_sum_zero([]) == [] and three_sum_zero([0, 0]) == []


def test_does_not_mutate():
    nums = [3, -3, 0, 1, -1]
    three_sum_zero(nums)
    assert nums == [3, -3, 0, 1, -1]


def test_random_against_brute_force():
    rng = random.Random(10)
    for _ in range(200):
        nums = [rng.randint(-6, 6) for _ in range(rng.randint(0, 14))]
        assert three_sum_zero(nums) == brute(nums), nums


def test_large_input():
    rng = random.Random(11)
    nums = [rng.randint(-1000, 1000) for _ in range(1500)]
    with time_limit(2):
        out = three_sum_zero(nums)
    assert out == sorted(set(out)) and all(sum(t) == 0 and list(t) == sorted(t) for t in out)
    assert len(out) > 1000
