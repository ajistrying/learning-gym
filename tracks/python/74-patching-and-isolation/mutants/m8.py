"""Exchange-rate client with hidden dependencies. Read-only: you write tests for this in exercise.py.

Hidden dependencies a test has to control: environment variables, the clock, the network.
"""
import json
import os
import time
from datetime import datetime, timezone
from urllib.request import urlopen

DEFAULT_BASE_URL = "https://rates.invalid"


def http_get_json(url: str) -> dict:
    """The only function that touches the network."""
    with urlopen(url, timeout=5) as resp:
        return json.load(resp)


class RateClient:
    def __init__(self, ttl: float = 300.0, clock=time.monotonic):
        self.ttl, self.clock = ttl, clock
        self._cache: dict[str, tuple[float, float]] = {}  # currency -> (fetched_at, rate)

    def get_rate(self, currency: str) -> float:
        """Return the exchange rate for `currency` (case-insensitive), e.g. "eur" -> 1.08.

        - Fetches `http_get_json(f"{base}/rates/{CURRENCY}")` and returns its "rate" field.
          `base` is the env var RATES_API_URL, or DEFAULT_BASE_URL when it is unset. If the env var
          RATES_API_KEY is set, the URL gets `?key=<value>` appended; otherwise no query string.
          Both env vars are read on every fetch, not once at import.
        - Each currency is cached separately. A cached rate is reused while less than `ttl` seconds
          (measured with `self.clock`) have passed since it was fetched; at exactly `ttl` it is
          fetched again. A cache miss makes exactly one network call.
        - Errors from the network call propagate, and nothing is cached.
        """
        currency = currency.upper()
        now = self.clock()
        hit = self._cache.get(currency)
        if hit is not None and now - hit[0] < self.ttl:
            return hit[1]
        url = f"{os.environ.get('RATES_API_URL', DEFAULT_BASE_URL)}/rates/{currency}"
        key = os.environ.get("RATES_API_KEY")
        if key:
            url += f"?key={key}"
        self._cache[currency] = (now, 0.0)  # reserve the slot
        rate = float(http_get_json(url)["rate"])
        self._cache[currency] = (now, rate)
        return rate


def market_open() -> bool:
    """Is the FX desk open right now? Monday-Friday, from 08:00 (inclusive) to 22:00 (exclusive) UTC.

    Reads the current time with `datetime.now(timezone.utc)`; there is no parameter to inject it.
    """
    now = datetime.now(timezone.utc)
    return now.weekday() < 5 and 8 <= now.hour < 22
