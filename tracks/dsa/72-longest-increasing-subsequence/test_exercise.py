import random
import signal
from contextlib import contextmanager
from itertools import combinations

from exercise import lis_length, lis_length_quadratic, longest_increasing_subsequence


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: O(n^2) is too slow here, use tails + bisect (O(n log n))")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(nums):
    for r in range(len(nums), 0, -1):
        for c in combinations(nums, r):
            if all(a < b for a, b in zip(c, c[1:])):
                return r
    return 0


def is_subsequence(sub, nums):
    it = iter(nums)
    return all(any(x == y for y in it) for x in sub)


def check_lis(nums, got, expected_len):
    assert isinstance(got, list)
    assert len(got) == expected_len, (nums, got)
    assert all(a < b for a, b in zip(got, got[1:])), f"not strictly increasing: {got}"
    assert is_subsequence(got, nums), f"{got} is not a subsequence of {nums}"


EXAMPLES = [
    ([10, 9, 2, 5, 3, 7, 101, 18], 4),
    ([0, 1, 0, 3, 2, 3], 4),
    ([7, 7, 7, 7], 1),  # strictly increasing: equal values do not chain
    ([], 0),
    ([5], 1),
    ([1, 2, 3, 4, 5], 5),
    ([5, 4, 3, 2, 1], 1),
    ([3, 10, 2, 1, 20], 3),
    ([-2, -1, -5, 0, -3, 4], 4),
]


def test_quadratic_examples():
    for nums, want in EXAMPLES:
        assert lis_length_quadratic(nums) == want, nums


def test_fast_examples():
    for nums, want in EXAMPLES:
        assert lis_length(nums) == want, nums


def test_reconstruct_examples():
    for nums, want in EXAMPLES:
        check_lis(nums, longest_increasing_subsequence(nums), want)
    # a tempting greedy picks [1, 2, 3, ...] early; the real LIS is the later run
    nums = [1, 2, 10, 11, 12, 3, 4, 5, 6, 7]
    check_lis(nums, longest_increasing_subsequence(nums), 7)


def test_random_against_brute():
    rng = random.Random(72)
    for _ in range(300):
        nums = [rng.randint(-5, 8) for _ in range(rng.randint(0, 11))]
        want = brute(nums)
        assert lis_length_quadratic(nums) == want, nums
        assert lis_length(nums) == want, nums
        check_lis(nums, longest_increasing_subsequence(nums), want)


def test_does_not_mutate_input():
    nums = [3, 1, 2, 5, 4]
    lis_length(nums)
    longest_increasing_subsequence(nums)
    assert nums == [3, 1, 2, 5, 4]


def test_large_inputs_need_n_log_n():
    rng = random.Random(7272)
    nums = [rng.randint(0, 10**9) for _ in range(100_000)]
    ramp = list(range(50_000))
    with time_limit(1.5):
        n = lis_length(nums)
        assert lis_length(ramp) == 50_000
        assert lis_length(ramp[::-1]) == 1
        seq = longest_increasing_subsequence(nums)
    assert 500 < n < 1000  # about 2 * sqrt(n) for random data
    check_lis(nums, seq, n)
