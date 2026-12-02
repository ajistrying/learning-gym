from typing import Protocol

import pytest

from exercise import RateLimiter, SlidingWindowLog, TokenBucket


class FakeClock:
    def __init__(self, now: float = 1000.0):
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def burst(limiter: RateLimiter, key: str, n: int) -> list[bool]:
    return [limiter.allow(key) for _ in range(n)]


def test_rate_limiter_is_a_protocol_both_satisfy():
    assert Protocol in RateLimiter.__mro__
    clock = FakeClock()
    limiters: list[RateLimiter] = [TokenBucket(2, 1.0, clock=clock), SlidingWindowLog(2, 1.0, clock=clock)]
    for limiter in limiters:
        assert burst(limiter, "k", 3) == [True, True, False]


# ---- token bucket ----

def test_bucket_starts_full_then_rejects():
    clock = FakeClock()
    tb = TokenBucket(capacity=3, refill_rate=1.0, clock=clock)
    assert burst(tb, "a", 4) == [True, True, True, False]


def test_bucket_refills_over_time_including_fractions():
    clock = FakeClock()
    tb = TokenBucket(capacity=2, refill_rate=0.5, clock=clock)
    assert burst(tb, "a", 2) == [True, True]
    clock.advance(1.5)
    assert tb.allow("a") is False      # 0.75 tokens: not a whole one
    clock.advance(0.5)
    assert tb.allow("a") is True       # 0.75 + 0.25 = 1.0
    assert tb.allow("a") is False


def test_rejected_requests_do_not_consume():
    clock = FakeClock()
    tb = TokenBucket(capacity=1, refill_rate=1.0, clock=clock)
    assert tb.allow("a")
    for _ in range(5):
        clock.advance(0.125)
        assert tb.allow("a") is False
    clock.advance(0.375)               # 1.0 s since the last allowed request
    assert tb.allow("a") is True


def test_bucket_is_capped_at_capacity_after_idle():
    clock = FakeClock()
    tb = TokenBucket(capacity=3, refill_rate=8.0, clock=clock)  # 1/8 is exact in binary floats
    burst(tb, "a", 3)
    clock.advance(3600)
    assert burst(tb, "a", 4) == [True, True, True, False]


def test_bucket_keys_are_independent():
    clock = FakeClock()
    tb = TokenBucket(capacity=1, refill_rate=1.0, clock=clock)
    assert tb.allow("a") and not tb.allow("a")
    assert tb.allow("b")


# ---- sliding-window log ----

def test_window_boundary_is_exact():
    clock = FakeClock(0.0)
    sw = SlidingWindowLog(limit=3, window=1.0, clock=clock)
    assert burst(sw, "a", 4) == [True, True, True, False]
    clock.now = 0.75
    assert sw.allow("a") is False
    clock.now = 1.0                    # requests at t=0 drop out at exactly t=1
    assert burst(sw, "a", 4) == [True, True, True, False]


def test_window_slides_one_request_at_a_time():
    clock = FakeClock(0.0)
    sw = SlidingWindowLog(limit=2, window=10.0, clock=clock)
    assert sw.allow("a")               # t=0
    clock.now = 4.0
    assert sw.allow("a")               # t=4
    clock.now = 9.0
    assert sw.allow("a") is False
    clock.now = 10.0                   # t=0 expired, t=4 still in window
    assert sw.allow("a") is True
    assert sw.allow("a") is False
    clock.now = 14.0                   # t=4 expired
    assert sw.allow("a") is True


def test_rejected_requests_are_not_logged():
    clock = FakeClock(0.0)
    sw = SlidingWindowLog(limit=1, window=10.0, clock=clock)
    assert sw.allow("a")               # t=0
    clock.now = 5.0
    assert sw.allow("a") is False      # rejected: must not extend the block
    clock.now = 10.0
    assert sw.allow("a") is True


def test_window_keys_are_independent():
    clock = FakeClock()
    sw = SlidingWindowLog(limit=1, window=60.0, clock=clock)
    assert [sw.allow("a"), sw.allow("b"), sw.allow("a"), sw.allow("b")] == [True, True, False, False]


# ---- validation ----

@pytest.mark.parametrize("make", [
    lambda: TokenBucket(0, 1.0),
    lambda: TokenBucket(1, 0),
    lambda: SlidingWindowLog(0, 1.0),
    lambda: SlidingWindowLog(1, 0),
    lambda: SlidingWindowLog(1, -5),
])
def test_invalid_configuration(make):
    with pytest.raises(ValueError):
        make()
