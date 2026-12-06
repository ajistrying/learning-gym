import random
import signal
from contextlib import contextmanager

from exercise import max_profit_cooldown, max_profit_fee


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: trying every buy/sell plan is exponential, track one value per state per day")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(prices, fee=0, cooldown=False):
    """Try every action on every day (plain recursion, fine for tiny inputs)."""
    def go(i, holding, cooling):
        if i == len(prices):
            return 0
        best = go(i + 1, holding, False)  # do nothing
        if holding:
            best = max(best, prices[i] - fee + go(i + 1, False, cooldown))
        elif not cooling:
            best = max(best, -prices[i] + go(i + 1, True, False))
        return best
    return go(0, False, False)


def test_cooldown_examples():
    assert max_profit_cooldown([1, 2, 3, 0, 2]) == 3  # buy, sell, cooldown, buy, sell
    assert max_profit_cooldown([1]) == 0
    assert max_profit_cooldown([]) == 0
    assert max_profit_cooldown([5, 4, 3, 2, 1]) == 0
    assert max_profit_cooldown([1, 2, 4]) == 3
    assert max_profit_cooldown([1, 4, 2, 7]) == 6  # selling at 4 then rebuying at 2 is blocked by cooldown


def test_fee_examples():
    assert max_profit_fee([1, 3, 2, 8, 4, 9], 2) == 8  # (8-1-2) + (9-4-2)
    assert max_profit_fee([1, 3, 7, 5, 10, 3], 3) == 6
    assert max_profit_fee([], 1) == 0
    assert max_profit_fee([1, 2], 5) == 0
    assert max_profit_fee([1, 5, 2, 6], 0) == 8  # no fee: take every rise


def test_random_against_brute():
    rng = random.Random(76)
    for _ in range(300):
        prices = [rng.randint(0, 12) for _ in range(rng.randint(0, 10))]
        assert max_profit_cooldown(prices) == brute(prices, cooldown=True), prices
        fee = rng.randint(0, 4)
        assert max_profit_fee(prices, fee) == brute(prices, fee=fee), (prices, fee)


def test_returns_int():
    assert type(max_profit_cooldown([3, 1])) is int
    assert type(max_profit_fee([3, 1], 1)) is int
    assert type(max_profit_cooldown([])) is int


def test_long_price_series():
    rng = random.Random(7676)
    prices = [rng.randint(1, 1000) for _ in range(200_000)]
    up = list(range(1, 100_001))
    with time_limit(1.5):
        assert max_profit_cooldown(up) == 99_999
        assert max_profit_fee(up, 10) == 99_989
        a = max_profit_cooldown(prices)
        b = max_profit_fee(prices, 50)
    assert a > 0 and b > 0
