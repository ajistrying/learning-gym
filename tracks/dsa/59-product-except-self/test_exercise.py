import inspect
import io
import math
import random
import re
import signal
import tokenize
from contextlib import contextmanager

import exercise
from exercise import longest_consecutive, product_except_self


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: this has an O(n) solution")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no division" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def test_no_division_or_sorting():
    src = code_only(inspect.getsource(exercise))
    assert "/" not in src, "no division: use prefix and suffix products"
    for banned in [r"\bsorted\s*\(", r"\.\s*sort\s*\("]:
        assert not re.search(banned, src), f"no sorting: use a set, not {banned!r}"


def brute_product(nums):
    return [math.prod(nums[:i] + nums[i + 1:]) for i in range(len(nums))]


def brute_consecutive(nums):
    s = set(nums)
    return max((next(k for k in range(len(s) + 2) if x + k not in s) for x in s), default=0)


def test_product_examples():
    assert product_except_self([2, 3, 4, 5]) == [60, 40, 30, 24]
    assert product_except_self([2, 0, 3, 4]) == [0, 24, 0, 0]
    assert product_except_self([0, 0, 3]) == [0, 0, 0]
    assert product_except_self([-1, 2]) == [2, -1]
    assert product_except_self([7]) == [1]
    assert product_except_self([]) == []


def test_consecutive_examples():
    assert longest_consecutive([100, 4, 200, 1, 3, 2]) == 4
    assert longest_consecutive([0, 0, -1]) == 2
    assert longest_consecutive([]) == 0
    assert longest_consecutive([5]) == 1
    assert longest_consecutive([9, 1, 4, 7, 3, -1, 0, 5, 8, -1, 6]) == 7


def test_random_against_brute_force():
    rng = random.Random(59)
    for _ in range(300):
        nums = [rng.randint(-3, 3) for _ in range(rng.randint(0, 10))]
        assert product_except_self(nums) == brute_product(nums), nums
        nums = [rng.randint(-10, 10) for _ in range(rng.randint(0, 15))]
        assert longest_consecutive(nums) == brute_consecutive(nums), nums


def test_large_inputs():
    n = 100_000
    nums = [1, -1] * (n // 2)
    with time_limit(1.5):
        out = product_except_self(nums)
    assert out[0] == 1 and out[1] == -1 and len(out) == n
    run = list(range(n))
    random.Random(60).shuffle(run)
    with time_limit(1.5):
        assert longest_consecutive(run + run) == n
    with time_limit(1.5):
        assert longest_consecutive(list(range(0, 2 * n, 2))) == 1
