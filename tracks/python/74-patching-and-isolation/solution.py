from datetime import datetime, timezone
from unittest.mock import patch

import pytest

import impl
from impl import RateClient, market_open

BASE = impl.DEFAULT_BASE_URL


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    """Every test starts from a known environment and can never reach the real network."""
    monkeypatch.delenv("RATES_API_URL", raising=False)
    monkeypatch.delenv("RATES_API_KEY", raising=False)

    def no_network(url):
        raise AssertionError(f"unexpected network call: {url}")

    # Patch the name where it is looked up: RateClient calls impl.http_get_json.
    monkeypatch.setattr(impl, "http_get_json", no_network)


@pytest.fixture
def api(monkeypatch):
    """A fake network that answers per currency and records every URL it was asked for."""
    calls = []
    rates = {"EUR": 1.08, "GBP": 1.27}

    def fake_get(url):
        calls.append(url)
        return {"rate": rates[url.split("/rates/")[1].split("?")[0]]}

    monkeypatch.setattr(impl, "http_get_json", fake_get)
    return calls


class FakeClock:
    def __init__(self, t=1000.0):
        self.t = t

    def __call__(self):
        return self.t


def test_default_url_without_env(api):
    assert RateClient().get_rate("eur") == 1.08
    assert api == [f"{BASE}/rates/EUR"]


def test_base_url_comes_from_env_and_no_key_means_no_query(api, monkeypatch):
    monkeypatch.setenv("RATES_API_URL", "https://rates.test")
    assert RateClient().get_rate("EUR") == 1.08
    assert api == ["https://rates.test/rates/EUR"]


def test_api_key_is_appended_when_set(api, monkeypatch):
    monkeypatch.setenv("RATES_API_KEY", "s3cret")
    RateClient().get_rate("gbp")
    assert api == [f"{BASE}/rates/GBP?key=s3cret"]


def test_cache_is_reused_until_exactly_ttl(api):
    clock = FakeClock(1000.0)
    client = RateClient(ttl=60, clock=clock)
    client.get_rate("EUR")
    assert len(api) == 1                 # a miss is exactly one call
    clock.t = 1059.5
    client.get_rate("EUR")
    assert len(api) == 1                 # still fresh
    clock.t = 1060.0
    client.get_rate("EUR")
    assert len(api) == 2                 # exactly ttl: fetched again


def test_each_currency_is_cached_separately(api):
    client = RateClient(clock=FakeClock())
    assert client.get_rate("EUR") == 1.08
    assert client.get_rate("GBP") == 1.27
    assert client.get_rate("EUR") == 1.08
    assert api == [f"{BASE}/rates/EUR", f"{BASE}/rates/GBP"]


def test_failed_fetch_propagates_and_is_not_cached():
    client = RateClient(clock=FakeClock())
    # unittest.mock.patch takes the dotted path where the name is LOOKED UP, not where it's defined.
    with patch("impl.http_get_json", side_effect=ConnectionError("down")):
        with pytest.raises(ConnectionError):
            client.get_rate("EUR")
    with patch("impl.http_get_json", return_value={"rate": 1.1}) as fake:
        assert client.get_rate("EUR") == 1.1
        fake.assert_called_once_with(f"{BASE}/rates/EUR")


def freeze_time(monkeypatch, when: datetime):
    """market_open calls datetime.now() itself, so swap impl's `datetime` for a subclass with a fixed now()."""
    class FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return when.astimezone(tz) if tz else when

    monkeypatch.setattr(impl, "datetime", FrozenDatetime)


@pytest.mark.parametrize(("when", "expected"), [
    (datetime(2026, 3, 9, 7, 59), False),    # Monday, just before opening
    (datetime(2026, 3, 9, 8, 0), True),      # opening minute
    (datetime(2026, 3, 13, 21, 59), True),   # Friday, last minute
    (datetime(2026, 3, 13, 22, 0), False),   # closing time is exclusive
    (datetime(2026, 3, 14, 12, 0), False),   # Saturday
    (datetime(2026, 3, 15, 12, 0), False),   # Sunday
])
def test_market_hours(monkeypatch, when, expected):
    freeze_time(monkeypatch, when.replace(tzinfo=timezone.utc))
    assert market_open() is expected
