import random
import signal
from contextlib import contextmanager
from itertools import product

from exercise import can_partition, count_target_sum, max_value


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: trying every subset is 2^n, use a DP table over sums")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_value(weights, values, capacity):
    best = 0
    for pick in product((0, 1), repeat=len(weights)):
        if sum(w for w, p in zip(weights, pick) if p) <= capacity:
            best = max(best, sum(v for v, p in zip(values, pick) if p))
    return best


def brute_partition(nums):
    total = sum(nums)
    return any(2 * sum(x for x, p in zip(nums, pick) if p) == total for pick in product((0, 1), repeat=len(nums)))


def brute_target(nums, target):
    return sum(1 for signs in product((1, -1), repeat=len(nums)) if sum(s * x for s, x in zip(signs, nums)) == target)


def test_max_value_examples():
    assert max_value([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9  # 3 + 4
    assert max_value([10, 20, 30], [60, 100, 120], 50) == 220
    assert max_value([], [], 10) == 0
    assert max_value([5], [10], 4) == 0
    assert max_value([3], [5], 0) == 0


def test_each_item_used_once():
    # the unbounded (coin change) loop would take the 5 twice for value 20
    assert max_value([5], [10], 10) == 10
    assert max_value([2, 3], [3, 4], 7) == 7


def test_can_partition_examples():
    assert can_partition([1, 5, 11, 5]) is True  # 11 | 1 + 5 + 5
    assert can_partition([1, 2, 3, 5]) is False
    assert can_partition([1, 5]) is False  # forward iteration "reuses" the 1 and says True
    assert can_partition([2, 2]) is True
    assert can_partition([]) is True  # two empty halves
    assert can_partition([7]) is False
    assert can_partition([0, 0]) is True


def test_count_target_sum_examples():
    assert count_target_sum([1, 1, 1, 1, 1], 3) == 5
    assert count_target_sum([1], 1) == 1
    assert count_target_sum([1], 2) == 0
    assert count_target_sum([1, 2], -1) == 1  # +1 -2
    assert count_target_sum([], 0) == 1
    assert count_target_sum([0, 0, 1], 1) == 4  # each zero can be +0 or -0
    assert count_target_sum([2, 3], 0) == 0


def test_random_against_brute():
    rng = random.Random(73)
    for _ in range(150):
        n = rng.randint(0, 9)
        w = [rng.randint(1, 10) for _ in range(n)]
        v = [rng.randint(0, 20) for _ in range(n)]
        cap = rng.randint(0, 30)
        assert max_value(w, v, cap) == brute_value(w, v, cap), (w, v, cap)
        nums = [rng.randint(0, 8) for _ in range(n)]
        assert can_partition(nums) == brute_partition(nums), nums
        t = rng.randint(-12, 12)
        assert count_target_sum(nums, t) == brute_target(nums, t), (nums, t)


def test_large_inputs():
    rng = random.Random(7373)
    w = [rng.randint(1, 100) for _ in range(100)]
    v = [rng.randint(1, 100) for _ in range(100)]
    nums = [rng.randint(1, 50) for _ in range(100)]
    with time_limit(2):
        assert max_value(w, v, 1000) > 0
        assert max_value(w, v, sum(w)) == sum(v)
        assert can_partition(nums + nums) is True
        assert can_partition([2] * 99 + [1]) is False
        assert can_partition([3] * 60 + [1] * 2) is True
        assert count_target_sum([1] * 40, 0) == 137846528820  # C(40, 20)
        assert count_target_sum(nums[:60], sum(nums[:60]) + 2) == 0
        assert count_target_sum([1] * 30 + [2] * 30, 10) > 0
