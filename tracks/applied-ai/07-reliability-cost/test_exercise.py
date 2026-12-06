import anthropic
import httpx2
import pytest

import replay
from exercise import (HANDBOOK, PRICES, ModelOption, ask_support, backoff_delay, cache_savings, cached_system,
                      call_with_retries, choose_model, cost_usd, create_with_fallback, make_client)
from replay import ReplayClient, load

live = pytest.mark.skipif(not replay.LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")
REQ = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
NO_JITTER = lambda: 1.0  # noqa: E731


def api_error(cls, status, headers=None):
    """Build the exception the SDK raises for an HTTP error, the same way the SDK does."""
    return cls("boom", response=httpx2.Response(status, headers=headers or {}, request=REQ), body=None)


def overloaded():
    return api_error(anthropic.OverloadedError, 529)


def script(*outcomes):
    """A zero-arg callable that raises/returns the outcomes in order, counting calls."""
    queue = list(outcomes)

    def fn():
        fn.calls += 1
        nxt = queue.pop(0)
        if isinstance(nxt, BaseException):
            raise nxt
        return nxt
    fn.calls = 0
    return fn


class TestRetries:
    def test_client_owns_no_retries_and_has_timeouts(self):
        client = make_client(api_key="sk-test-not-real")
        assert client.max_retries == 0, "you retry yourself, so turn the SDK's retries off (or you retry twice)"
        assert client.timeout.connect <= 10 and client.timeout.read <= 60

    def test_exponential_backoff_with_cap(self):
        assert [backoff_delay(a, jitter=NO_JITTER) for a in range(6)] == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0]
        assert backoff_delay(2, jitter=lambda: 0.25) == 0.5, "full jitter: scale the delay by jitter()"

    def test_retry_after_header_wins(self):
        err = api_error(anthropic.RateLimitError, 429, {"retry-after": "3"})
        assert backoff_delay(0, err, jitter=NO_JITTER) == 3.0

    def test_retries_transient_errors_then_succeeds(self):
        sleeps = []
        fn = script(overloaded(), api_error(anthropic.RateLimitError, 429), anthropic.APITimeoutError(REQ), "ok")
        assert call_with_retries(fn, sleep=sleeps.append, jitter=NO_JITTER) == "ok"
        assert fn.calls == 4 and sleeps == [0.5, 1.0, 2.0]

    def test_gives_up_after_max_attempts(self):
        sleeps = []
        fn = script(*[overloaded() for _ in range(5)])
        with pytest.raises(anthropic.OverloadedError):
            call_with_retries(fn, max_attempts=3, sleep=sleeps.append, jitter=NO_JITTER)
        assert fn.calls == 3 and len(sleeps) == 2, "no sleep after the final failure"

    def test_client_errors_are_not_retried(self):
        sleeps = []
        fn = script(api_error(anthropic.BadRequestError, 400), "never")
        with pytest.raises(anthropic.BadRequestError):
            call_with_retries(fn, sleep=sleeps.append)
        assert fn.calls == 1 and sleeps == [], "a 400 fails the same way every time: fix the request instead"


class TestFallback:
    def test_falls_back_when_the_primary_stays_overloaded(self):
        client = ReplayClient(overloaded(), overloaded(), "cache_read")
        msg = create_with_fallback(client, ["claude-sonnet-5-5", "claude-haiku-5-5"], max_attempts=2,
                                   sleep=lambda s: None, max_tokens=100,
                                   messages=[{"role": "user", "content": "hi"}])
        assert msg == load("cache_read")
        assert [r["model"] for r in client.requests] == ["claude-sonnet-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
        assert all(r["max_tokens"] == 100 for r in client.requests)

    def test_no_fallback_for_a_bad_request(self):
        client = ReplayClient(api_error(anthropic.BadRequestError, 400), "cache_read")
        with pytest.raises(anthropic.BadRequestError):
            create_with_fallback(client, ["claude-sonnet-5-5", "claude-haiku-5-5"], sleep=lambda s: None,
                                 max_tokens=100, messages=[])
        assert len(client.requests) == 1

    def test_raises_when_every_model_fails(self):
        client = ReplayClient(*[overloaded() for _ in range(4)])
        with pytest.raises(anthropic.OverloadedError):
            create_with_fallback(client, ["a", "b"], max_attempts=2, sleep=lambda s: None, max_tokens=1, messages=[])


class TestCaching:
    def test_cache_breakpoint_on_the_stable_system_prompt(self):
        assert cached_system("abc") == [{"type": "text", "text": "abc", "cache_control": {"type": "ephemeral"}}]

    def test_two_requests_share_a_byte_identical_prefix(self):
        client = ReplayClient("cache_write", "cache_read")  # real responses, recorded back to back
        first = ask_support(client, "Can I return hiking boots I wore on one trail?")
        second = ask_support(client, "How long does express shipping take?")
        a, b = client.requests
        assert a["system"] == b["system"] == cached_system(HANDBOOK), "the cached prefix must not change"
        assert first.usage.cache_creation_input_tokens > 1000 and first.usage.cache_read_input_tokens == 0
        assert second.usage.cache_read_input_tokens == first.usage.cache_creation_input_tokens

    def test_cost_counts_all_four_token_kinds(self):
        u, p = load("cache_write").usage, PRICES["claude-haiku-5-5"]
        expected = (u.input_tokens * p["input"] + u.cache_creation_input_tokens * p["cache_write"]
                    + u.output_tokens * p["output"]) / 1e6
        assert cost_usd(u, "claude-haiku-5-5") == pytest.approx(expected)
        u = load("cache_read").usage
        expected = (u.input_tokens * p["input"] + u.cache_read_input_tokens * p["cache_read"]
                    + u.output_tokens * p["output"]) / 1e6
        assert cost_usd(u, "claude-haiku-5-5") == pytest.approx(expected)

    def test_savings_negative_on_write_positive_on_read(self):
        write, read = load("cache_write").usage, load("cache_read").usage
        p = PRICES["claude-sonnet-5-5"]
        assert cache_savings(write, "claude-sonnet-5-5") == pytest.approx(
            -write.cache_creation_input_tokens * (p["cache_write"] - p["input"]) / 1e6)
        assert cache_savings(read, "claude-sonnet-5-5") == pytest.approx(
            read.cache_read_input_tokens * (p["input"] - p["cache_read"]) / 1e6)
        two_calls = cache_savings(write, "claude-sonnet-5-5") + cache_savings(read, "claude-sonnet-5-5")
        assert two_calls > 0, "with a 5-minute TTL, the second request already pays the write back"


class TestModelChoice:
    OPTIONS = [ModelOption("claude-opus-5-5", 0.97, 6.0), ModelOption("claude-sonnet-5-5", 0.93, 3.0),
               ModelOption("claude-haiku-5-5", 0.81, 0.9)]

    def test_cheapest_model_that_clears_the_bar(self):
        kw = dict(input_tokens=2000, output_tokens=300)
        assert choose_model(self.OPTIONS, min_quality=0.8, max_latency_s=10, **kw) == "claude-haiku-5-5"
        assert choose_model(self.OPTIONS, min_quality=0.9, max_latency_s=10, **kw) == "claude-sonnet-5-5"
        assert choose_model(self.OPTIONS, min_quality=0.95, max_latency_s=10, **kw) == "claude-opus-5-5"

    def test_latency_budget_and_no_fit(self):
        with pytest.raises(ValueError):
            choose_model(self.OPTIONS, min_quality=0.95, max_latency_s=4, input_tokens=1, output_tokens=1)


@live
def test_live_cache_hit():
    client = make_client()
    ask_support(client, "Do gift cards expire?", model=replay.LIVE_MODEL)
    second = call_with_retries(lambda: ask_support(client, "Can I combine two discount codes?",
                                                   model=replay.LIVE_MODEL))
    assert second.usage.cache_read_input_tokens > 0, "same prefix within 5 minutes should read the cache"
