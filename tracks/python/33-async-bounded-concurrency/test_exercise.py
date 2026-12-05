import asyncio

import pytest

from exercise import fetch_all, fetch_with_retry

HANG = object()  # a response that never arrives


class FakeHttp:
    """Scripted async fetch. Each URL gets a list of outcomes, one per call; the last one repeats."""

    def __init__(self, script: dict[str, list] | None = None) -> None:
        self.script = script or {}
        self.calls: list[str] = []
        self.active = 0
        self.max_active = 0

    async def __call__(self, url: str) -> str:
        self.calls.append(url)
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            for _ in range(3):              # yield to the event loop so others can start
                await asyncio.sleep(0)
            outcomes = self.script.get(url, [f"body of {url}"])
            outcome = outcomes[min(self.calls.count(url), len(outcomes)) - 1]
            if outcome is HANG:
                await asyncio.Event().wait()
            if isinstance(outcome, Exception):
                raise outcome
            return outcome
        finally:
            self.active -= 1


class FakeSleep:
    def __init__(self) -> None:
        self.delays: list[float] = []

    async def __call__(self, seconds: float) -> None:
        self.delays.append(seconds)
        await asyncio.sleep(0)


def run(coro):
    return asyncio.run(coro)


# ---- fetch_with_retry ----

def test_success_first_try():
    http, sleep = FakeHttp(), FakeSleep()
    assert run(fetch_with_retry(http, "a", sleep=sleep)) == "body of a"
    assert http.calls == ["a"] and sleep.delays == []


def test_retries_with_exponential_backoff():
    http = FakeHttp({"a": [ConnectionError(), ConnectionError(), "ok"]})
    sleep = FakeSleep()
    assert run(fetch_with_retry(http, "a", retries=2, backoff=1.0, sleep=sleep)) == "ok"
    assert http.calls == ["a"] * 3 and sleep.delays == [1.0, 2.0]


def test_gives_up_after_retries():
    http = FakeHttp({"a": [ConnectionError("down")]})
    sleep = FakeSleep()
    with pytest.raises(ConnectionError):
        run(fetch_with_retry(http, "a", retries=2, backoff=1.0, sleep=sleep))
    assert len(http.calls) == 3 and sleep.delays == [1.0, 2.0]


def test_does_not_retry_non_transient_errors():
    http = FakeHttp({"a": [ValueError("bad url")]})
    with pytest.raises(ValueError):
        run(fetch_with_retry(http, "a", retries=5, sleep=FakeSleep()))
    assert http.calls == ["a"]


def test_timeout_is_retried_then_raised():
    http = FakeHttp({"a": [HANG]})
    sleep = FakeSleep()
    with pytest.raises(TimeoutError):
        run(fetch_with_retry(http, "a", retries=1, timeout=0.01, backoff=1.0, sleep=sleep))
    assert len(http.calls) == 2 and sleep.delays == [1.0]
    assert http.active == 0, "the timed-out call must be cancelled"


def test_timeout_then_success():
    http = FakeHttp({"a": [HANG, "late but ok"]})
    assert run(fetch_with_retry(http, "a", retries=1, timeout=0.01, sleep=FakeSleep())) == "late but ok"


# ---- fetch_all ----

def test_bounded_concurrency():
    urls = [f"u{i}" for i in range(10)]
    http = FakeHttp()
    results = run(fetch_all(urls, http, limit=3, sleep=FakeSleep()))
    assert http.max_active == 3, "must run up to `limit` at once, never more"
    assert results == {u: f"body of {u}" for u in urls}
    assert list(results) == urls


def test_runs_everything_concurrently_when_limit_allows():
    http = FakeHttp()
    run(fetch_all(["a", "b", "c"], http, limit=10, sleep=FakeSleep()))
    assert http.max_active == 3


def test_failures_are_returned_not_raised():
    http = FakeHttp({"bad": [ValueError("nope")], "flaky": [ConnectionError(), "recovered"]})
    results = run(fetch_all(["ok", "bad", "flaky"], http, limit=2, sleep=FakeSleep()))
    assert results["ok"] == "body of ok"
    assert isinstance(results["bad"], ValueError)
    assert results["flaky"] == "recovered"


def test_duplicate_urls_fetched_once():
    http = FakeHttp()
    results = run(fetch_all(["a", "b", "a"], http, sleep=FakeSleep()))
    assert sorted(http.calls) == ["a", "b"] and list(results) == ["a", "b"]


def test_empty_and_invalid():
    assert run(fetch_all([], FakeHttp())) == {}
    with pytest.raises(ValueError):
        run(fetch_all(["a"], FakeHttp(), limit=0))
