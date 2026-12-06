import random
import signal
from contextlib import contextmanager

from exercise import max_water, trapped_rain


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: walk two pointers inward, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_container(h):
    return max((min(h[i], h[j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h))), default=0)


def brute_rain(h):
    return sum(max(0, min(max(h[:i + 1]), max(h[i:])) - h[i]) for i in range(len(h)))


def test_container_examples():
    assert max_water([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
    assert max_water([1, 1]) == 1
    assert max_water([4, 3, 2, 1, 4]) == 16
    assert max_water([5]) == 0
    assert max_water([]) == 0


def test_rain_examples():
    assert trapped_rain([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6
    assert trapped_rain([4, 2, 0, 3, 2, 5]) == 9
    assert trapped_rain([3, 0, 3]) == 3
    assert trapped_rain([1, 2, 3, 4]) == 0
    assert trapped_rain([5, 1]) == 0
    assert trapped_rain([]) == 0


def test_random_against_brute_force():
    rng = random.Random(61)
    for _ in range(400):
        h = [rng.randint(0, 6) for _ in range(rng.randint(0, 14))]
        assert max_water(h) == brute_container(h), h
        assert trapped_rain(h) == brute_rain(h), h


def test_large_inputs():
    n = 100_000
    valley = list(range(n, 0, -1)) + list(range(1, n + 1))
    with time_limit(1.5):
        assert max_water(valley) == n * (2 * n - 1)
    with time_limit(1.5):
        assert trapped_rain(valley) == n * (n - 1)
    rng = random.Random(62)
    h = [rng.randint(0, 1000) for _ in range(n)]
    with time_limit(1.5):
        assert trapped_rain([1001] + h + [1001]) == sum(1001 - x for x in h)
