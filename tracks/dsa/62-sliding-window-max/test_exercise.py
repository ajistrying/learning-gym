import inspect
import io
import random
import re
import signal
import tokenize
from contextlib import contextmanager

import exercise
from exercise import window_max


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: keep a monotonic deque, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no heapq" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def test_uses_a_deque_not_a_heap():
    src = code_only(inspect.getsource(exercise))
    assert not re.search(r"\bheapq\b", src), "a heap works in O(n log n); this exercise is about the O(n) deque"


def brute(nums, k):
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]


def test_examples():
    assert window_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
    assert window_max([1], 1) == [1]
    assert window_max([4, 2], 2) == [4]
    assert window_max([9, 8, 7, 6], 2) == [9, 8, 7]
    assert window_max([2, 2, 2], 2) == [2, 2]
    assert window_max([5, 1, 2], 1) == [5, 1, 2]
    assert window_max([], 3) == []


def test_random_against_brute_force():
    rng = random.Random(65)
    for _ in range(400):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(1, 20))]
        k = rng.randint(1, len(nums))
        assert window_max(nums, k) == brute(nums, k), (nums, k)


def test_large_inputs():
    n, k = 200_000, 50_000
    falling = list(range(n, 0, -1))
    with time_limit(1.5):
        assert window_max(falling, k) == list(range(n, k - 1, -1))
    rng = random.Random(66)
    nums = [rng.randint(0, 10**6) for _ in range(n)]
    with time_limit(1.5):
        out = window_max(nums, k)
    assert len(out) == n - k + 1 and out[0] == max(nums[:k]) and out[-1] == max(nums[-k:])
