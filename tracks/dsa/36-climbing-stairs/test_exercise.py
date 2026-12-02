import signal
from contextlib import contextmanager

from exercise import count_ways, min_cost_to_top


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: store subproblem answers (DP)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def test_count_ways_small():
    assert [count_ways(n) for n in range(7)] == [1, 1, 2, 3, 5, 8, 13]
    assert count_ways(4, (1, 3)) == 3
    assert count_ways(3, (2,)) == 0
    assert count_ways(6, (2,)) == 1
    assert count_ways(5, (1, 2, 3)) == 13


def test_count_ways_large():
    with time_limit(1):
        assert count_ways(1000) == fib(1001)
        assert count_ways(500, (1, 5, 10)) > 0


def test_min_cost_examples():
    assert min_cost_to_top([10, 15, 20]) == 15
    assert min_cost_to_top([1, 100, 1, 1, 1, 100, 1, 1, 100, 1]) == 6
    assert min_cost_to_top([]) == 0
    assert min_cost_to_top([5]) == 0
    assert min_cost_to_top([5, 3]) == 3


def test_min_cost_large():
    cost = [(i * 37) % 11 for i in range(100_000)]
    with time_limit(1):
        got = min_cost_to_top(cost)
    assert 0 <= got <= sum(cost)
