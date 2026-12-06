import asyncio

import pytest

from impl import fetch_all

# anyio's pytest plugin runs `async def` tests marked like this in an event loop (asyncio backend).
pytestmark = pytest.mark.anyio


class FakeFetch:
    """An async fake that really awaits, and records what happened to every call."""

    def __init__(self, delays=None, errors=None, default_delay=0.02):
        self.delays, self.errors, self.default_delay = delays or {}, errors or {}, default_delay
        self.in_flight = self.max_in_flight = 0
        self.finished, self.cancelled = [], []

    async def __call__(self, url):
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(self.delays.get(url, self.default_delay))
            if url in self.errors:
                raise self.errors[url]
            self.finished.append(url)
            return f"body:{url}"
        except asyncio.CancelledError:
            self.cancelled.append(url)
            raise
        finally:
            self.in_flight -= 1


async def test_results_keep_input_order_not_completion_order():
    fetch = FakeFetch(delays={"a": 0.15, "b": 0.05, "c": 0.10})
    assert await fetch_all(["a", "b", "c"], fetch) == ["body:a", "body:b", "body:c"]


async def test_runs_exactly_limit_fetches_at_once():
    fetch = FakeFetch()
    urls = [f"u{i}" for i in range(10)]
    assert await fetch_all(urls, fetch, limit=3) == [f"body:{u}" for u in urls]
    assert fetch.max_in_flight == 3   # == not <=: "never more" AND "actually concurrent"


async def test_slow_fetch_times_out_to_none_and_is_cancelled():
    fetch = FakeFetch(delays={"fast": 0.01, "slow": 0.5})
    assert await fetch_all(["fast", "slow"], fetch, timeout=0.1) == ["body:fast", None]
    assert fetch.cancelled == ["slow"]   # cancelled before fetch_all returned, not leaked


async def test_error_propagates_and_cancels_the_rest():
    fetch = FakeFetch(delays={"bad": 0.01, "slow": 0.5}, errors={"bad": ValueError("boom")})
    with pytest.raises(ValueError, match="boom"):
        await fetch_all(["slow", "bad"], fetch)
    assert fetch.cancelled == ["slow"]
    assert fetch.in_flight == 0


async def test_empty_input():
    assert await fetch_all([], FakeFetch()) == []


def test_limit_must_be_positive():
    # The other way to test async code: a plain sync test that drives the coroutine with asyncio.run.
    with pytest.raises(ValueError, match="limit"):
        asyncio.run(fetch_all(["a"], FakeFetch(), limit=0))
