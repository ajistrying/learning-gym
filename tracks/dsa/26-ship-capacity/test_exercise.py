import random
import signal
from contextlib import contextmanager

from exercise import days_needed, min_capacity


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: binary search the capacity")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(weights, days):
    c = max(weights)
    while days_needed(weights, c) > days:
        c += 1
    return c


def test_days_needed():
    w = [3, 2, 2, 4, 1, 4]
    assert days_needed(w, 6) == 3
    assert days_needed(w, 5) == 4
    assert days_needed(w, 16) == 1
    assert days_needed([5], 5) == 1


def test_examples():
    assert min_capacity([3, 2, 2, 4, 1, 4], 3) == 6
    assert min_capacity([1, 2, 3, 4, 5], 1) == 15
    assert min_capacity([7, 2, 5, 10, 8], 5) == 10
    assert min_capacity([7, 2, 5, 10, 8], 2) == 18
    assert min_capacity([9], 4) == 9


def test_random_against_brute_force():
    rng = random.Random(18)
    for _ in range(200):
        w = [rng.randint(1, 10) for _ in range(rng.randint(1, 10))]
        d = rng.randint(1, len(w) + 1)
        assert min_capacity(w, d) == brute(w, d), (w, d)


def test_large_weights():
    rng = random.Random(19)
    w = [rng.randint(1, 10**6) for _ in range(20_000)]
    with time_limit(2):
        c = min_capacity(w, 37)
    assert days_needed(w, c) <= 37 < days_needed(w, c - 1)
