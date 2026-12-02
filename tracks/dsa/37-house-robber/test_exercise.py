import itertools
import random
import signal
from contextlib import contextmanager

from exercise import max_loot, max_loot_circle


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use DP, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(values, circle):
    n, best = len(values), 0
    for picks in itertools.product([0, 1], repeat=n):
        if any(picks[i] and picks[i + 1] for i in range(n - 1)):
            continue
        if circle and n > 1 and picks[0] and picks[-1]:
            continue
        best = max(best, sum(v for v, p in zip(values, picks) if p))
    return best


def test_examples():
    assert max_loot([2, 7, 9, 3, 1]) == 12
    assert max_loot([3, 4, 3]) == 6
    assert max_loot([]) == 0 and max_loot([4]) == 4
    assert max_loot_circle([2, 3, 2]) == 3
    assert max_loot_circle([1, 2, 3, 1]) == 4
    assert max_loot_circle([5]) == 5 and max_loot_circle([]) == 0
    assert max_loot_circle([1, 9]) == 9


def test_random_against_brute_force():
    rng = random.Random(28)
    for _ in range(300):
        values = [rng.randint(0, 20) for _ in range(rng.randint(0, 10))]
        assert max_loot(values) == brute(values, False), values
        assert max_loot_circle(values) == brute(values, True), values


def test_large():
    values = [(i * 7919) % 1000 for i in range(200_000)]
    with time_limit(1.5):
        a, b = max_loot(values), max_loot_circle(values)
    assert b <= a <= sum(values)
