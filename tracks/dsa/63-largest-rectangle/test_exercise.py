import random
import signal
from contextlib import contextmanager

from exercise import largest_rectangle, maximal_rectangle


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


def brute_hist(h):
    best = 0
    for i in range(len(h)):
        low = h[i]
        for j in range(i, len(h)):
            low = min(low, h[j])
            best = max(best, low * (j - i + 1))
    return best


def brute_grid(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    best = 0
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    if all(grid[r][c] == "1" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)):
                        best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
    return best


def test_histogram_examples():
    assert largest_rectangle([2, 1, 5, 6, 2, 3]) == 10
    assert largest_rectangle([2, 4]) == 4
    assert largest_rectangle([1, 1, 1, 1]) == 4
    assert largest_rectangle([6, 2, 5, 4, 5, 1, 6]) == 12
    assert largest_rectangle([0]) == 0
    assert largest_rectangle([]) == 0


def test_histogram_does_not_mutate_input():
    h = [2, 1, 2]
    assert largest_rectangle(h) == 3
    assert h == [2, 1, 2]


def test_maximal_rectangle_examples():
    grid = ["10100", "10111", "11111", "10010"]
    assert maximal_rectangle(grid) == 6
    assert maximal_rectangle(["0"]) == 0
    assert maximal_rectangle(["1"]) == 1
    assert maximal_rectangle(["111", "111"]) == 6
    assert maximal_rectangle([]) == 0


def test_random_against_brute_force():
    rng = random.Random(67)
    for _ in range(300):
        h = [rng.randint(0, 6) for _ in range(rng.randint(0, 15))]
        assert largest_rectangle(h) == brute_hist(h), h
    for _ in range(150):
        rows, cols = rng.randint(1, 5), rng.randint(1, 5)
        grid = ["".join(rng.choice("0111") for _ in range(cols)) for _ in range(rows)]
        assert maximal_rectangle(grid) == brute_grid(grid), grid


def test_large_inputs():
    n = 100_000
    with time_limit(1.5):
        assert largest_rectangle(list(range(1, n + 1))) == (n // 2) * (n - n // 2 + 1)
    with time_limit(1.5):
        assert largest_rectangle([7] * n) == 7 * n
    grid = ["1" * 300] * 300
    grid[150] = "1" * 150 + "0" + "1" * 149
    with time_limit(1.5):
        assert maximal_rectangle(grid) == 300 * 150
