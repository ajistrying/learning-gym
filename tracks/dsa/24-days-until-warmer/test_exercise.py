import random
import signal
from contextlib import contextmanager

from exercise import days_until_warmer


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use a monotonic stack, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(temps):
    out = []
    for i, t in enumerate(temps):
        out.append(next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0))
    return out


def test_examples():
    assert days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
    assert days_until_warmer([]) == []
    assert days_until_warmer([5, 5, 6]) == [2, 1, 0]
    assert days_until_warmer([9, 8, 7, 6]) == [0, 0, 0, 0]
    assert days_until_warmer([1, 2, 3]) == [1, 1, 0]


def test_random_against_brute_force():
    rng = random.Random(17)
    for _ in range(300):
        temps = [rng.randint(30, 40) for _ in range(rng.randint(0, 20))]
        assert days_until_warmer(temps) == brute(temps), temps


def test_large_inputs():
    n = 100_000
    falling_then_peak = list(range(n, 0, -1)) + [n + 1]
    with time_limit(1.5):
        out = days_until_warmer(falling_then_peak)
    assert out[0] == n and out[n - 1] == 1 and out[n] == 0
    with time_limit(1.5):
        assert days_until_warmer([7] * n) == [0] * n
