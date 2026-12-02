import random
import time

import pytest

from exercise import MinStack


def test_lifo():
    s = MinStack()
    assert s.is_empty() and len(s) == 0
    for x in (5, 3, 7):
        s.push(x)
    assert s.peek() == 7 and s.pop() == 7 and s.peek() == 3 and len(s) == 2


def test_empty_errors():
    s = MinStack()
    for op in (s.pop, s.peek, s.min):
        with pytest.raises(IndexError):
            op()


def test_min_tracks_pops():
    s = MinStack()
    for x in (5, 3, 7, 3, 1):
        s.push(x)
    expected = [1, 3, 3, 3, 5]
    for m in expected:
        assert s.min() == m
        s.pop()
    assert s.is_empty()


def test_matches_brute_force():
    rng = random.Random(1)
    s, ref = MinStack(), []
    for _ in range(2000):
        if ref and rng.random() < 0.4:
            assert s.pop() == ref.pop()
        else:
            x = rng.randint(-50, 50)
            s.push(x)
            ref.append(x)
        if ref:
            assert s.min() == min(ref) and s.peek() == ref[-1]


def test_min_is_constant_time():
    s = MinStack()
    for i in range(200_000, 0, -1):
        s.push(i)
    start = time.perf_counter()
    for _ in range(20_000):
        s.min()
    assert time.perf_counter() - start < 0.5, "min() looks like it scans the stack"
