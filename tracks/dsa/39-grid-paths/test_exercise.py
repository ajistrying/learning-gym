import math
import random
import signal
from contextlib import contextmanager
from functools import cache

from exercise import count_paths, min_path_cost


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: fill a DP table instead of exploring paths")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_paths(grid):
    R, C = len(grid), len(grid[0])

    @cache
    def go(r, c):
        if r >= R or c >= C or grid[r][c] == "#":
            return 0
        if (r, c) == (R - 1, C - 1):
            return 1
        return go(r + 1, c) + go(r, c + 1)
    return go(0, 0)


def test_count_examples():
    assert count_paths(["...", ".#.", "..."]) == 2
    assert count_paths(["...", "...", "..."]) == 6
    assert count_paths(["."]) == 1
    assert count_paths(["#"]) == 0
    assert count_paths(["..", ".#"]) == 0
    assert count_paths(["#.", ".."]) == 0
    assert count_paths([".#.."]) == 0
    assert count_paths(["....."]) == 1


def test_count_random():
    rng = random.Random(29)
    for _ in range(200):
        R, C = rng.randint(1, 6), rng.randint(1, 6)
        grid = ["".join("#" if rng.random() < 0.2 else "." for _ in range(C)) for _ in range(R)]
        assert count_paths(grid) == brute_paths(grid), grid


def test_count_large():
    with time_limit(1):
        assert count_paths(["." * 100] * 100) == math.comb(198, 99)


def test_min_cost_examples():
    assert min_path_cost([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
    assert min_path_cost([[5]]) == 5
    assert min_path_cost([[1, 2, 3]]) == 6
    assert min_path_cost([[1], [2], [3]]) == 6
    assert min_path_cost([[1, 2, 3], [4, 5, 6]]) == 12


def test_min_cost_large():
    rng = random.Random(30)
    costs = [[rng.randint(0, 9) for _ in range(300)] for _ in range(300)]
    with time_limit(1.5):
        got = min_path_cost(costs)
    assert costs[0][0] + costs[-1][-1] <= got <= 9 * 599
