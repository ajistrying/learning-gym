import inspect
import io
import random
import re
import signal
import statistics
import tokenize
from contextlib import contextmanager

import pytest

import exercise
from exercise import MedianFinder, sliding_median


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: keep two heaps, O(log n) per add")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no sorting" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def test_median_finder_uses_heaps_not_sorting():
    src = code_only(inspect.getsource(exercise.MedianFinder))
    for banned in [r"\bsorted\s*\(", r"\.\s*sort\s*\(", r"\bbisect\b", r"\binsort\b", r"\bstatistics\b"]:
        assert not re.search(banned, src), f"use two heaps, not {banned!r}"


def test_examples():
    mf = MedianFinder()
    mf.add(1)
    assert mf.median() == 1.0
    mf.add(2)
    assert mf.median() == 1.5
    mf.add(3)
    assert mf.median() == 2.0
    mf.add(-10)
    assert mf.median() == 1.5
    mf.add(-10)
    assert mf.median() == 1.0


def test_duplicates_and_negatives():
    mf = MedianFinder()
    for x in [5, 5, 5, 5]:
        mf.add(x)
        assert mf.median() == 5.0
    mf2 = MedianFinder()
    for x, want in [(-1, -1.0), (-2, -1.5), (-3, -2.0), (-4, -2.5)]:
        mf2.add(x)
        assert mf2.median() == want


def test_instances_are_independent():
    a, b = MedianFinder(), MedianFinder()
    a.add(1)
    b.add(100)
    assert a.median() == 1.0 and b.median() == 100.0


def test_random_against_statistics():
    rng = random.Random(68)
    for _ in range(100):
        mf, seen = MedianFinder(), []
        for _ in range(rng.randint(1, 30)):
            x = rng.randint(-20, 20)
            mf.add(x)
            seen.append(x)
            assert mf.median() == statistics.median(seen), seen


def test_large_stream():
    rng = random.Random(69)
    n = 300_000
    nums = [rng.randint(-10**9, 10**9) for _ in range(n)]
    mf, got = MedianFinder(), {}
    with time_limit(1.5):
        for i, x in enumerate(nums, 1):
            mf.add(x)
            m = mf.median()
            if i % 37_500 == 0 or i == 1:
                got[i] = m
    for i, m in got.items():
        prefix = sorted(nums[:i])
        assert m == (float(prefix[i // 2]) if i % 2 else (prefix[i // 2 - 1] + prefix[i // 2]) / 2)


# Stretch: sliding_median is optional; these tests are skipped while it raises NotImplementedError.
def stretch(nums, k):
    try:
        return sliding_median(nums, k)
    except NotImplementedError:
        pytest.skip("stretch: sliding_median not implemented")


def test_stretch_sliding_median():
    assert stretch([1, 3, -1, -3, 5, 3, 6, 7], 3) == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]
    assert stretch([1, 2, 3, 4, 2, 3, 1, 4, 2], 3) == [2.0, 3.0, 3.0, 3.0, 2.0, 3.0, 2.0]
    assert stretch([1, 4, 2, 3], 4) == [2.5]
    assert stretch([5, 5, 5], 1) == [5.0, 5.0, 5.0]
    rng = random.Random(70)
    for _ in range(200):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(1, 20))]
        k = rng.randint(1, len(nums))
        want = [statistics.median(nums[i:i + k]) for i in range(len(nums) - k + 1)]
        assert stretch(nums, k) == want, (nums, k)
