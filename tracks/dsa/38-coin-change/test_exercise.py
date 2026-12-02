import signal
from contextlib import contextmanager
from functools import cache

from exercise import count_combinations, min_coins


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use a DP table over amounts")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_min(coins, amount):
    @cache
    def go(a):
        if a == 0:
            return 0
        options = [go(a - c) for c in coins if c <= a]
        options = [o for o in options if o >= 0]
        return 1 + min(options) if options else -1
    return go(amount)


def test_min_examples():
    assert min_coins([1, 3, 4], 6) == 2
    assert min_coins([2], 3) == -1
    assert min_coins([1, 2, 5], 11) == 3
    assert min_coins([7], 0) == 0
    assert min_coins([5, 10], 3) == -1


def test_min_against_reference():
    for coins in ([1, 5, 6, 9], [3, 7], [2, 5, 10, 20], [4, 6, 9]):
        for amount in range(0, 60):
            assert min_coins(coins, amount) == brute_min(tuple(coins), amount), (coins, amount)


def test_count_examples():
    assert count_combinations([1, 2, 5], 5) == 4
    assert count_combinations([2], 3) == 0
    assert count_combinations([10], 10) == 1
    assert count_combinations([3, 5], 0) == 1
    assert count_combinations([2, 1], 4) == 3  # order of coins in the input must not matter


def test_large_amounts():
    with time_limit(1.5):
        assert min_coins([186, 419, 83, 408], 6249) == 20
        assert count_combinations([1, 2, 5, 10, 20, 50, 100, 200], 1000) == 321335886
        assert min_coins([7, 13], 10_000) > 0
