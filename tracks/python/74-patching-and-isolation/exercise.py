"""Write tests for impl.RateClient and impl.market_open (read impl.py; the docstrings are the spec).

Both have hidden dependencies your tests must take control of:
- environment variables  -> monkeypatch.setenv / monkeypatch.delenv
- the network            -> replace impl.http_get_json (monkeypatch.setattr or unittest.mock.patch),
                            patched where it is LOOKED UP; no test may touch the real network
- the clock              -> RateClient takes an injected `clock`; market_open doesn't, so you have to
                            patch the `datetime` name that impl.py uses

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
(While grading, real network access is blocked: an unpatched call fails the test.)
"""
from datetime import datetime, timezone
from unittest.mock import patch

import pytest

import impl
from impl import RateClient, market_open


def test_rate_is_fetched_from_the_default_url(monkeypatch):
    monkeypatch.delenv("RATES_API_URL", raising=False)
    monkeypatch.delenv("RATES_API_KEY", raising=False)
    with patch("impl.http_get_json", return_value={"rate": 1.08}) as fake:
        assert RateClient().get_rate("eur") == 1.08
    fake.assert_called_once_with(f"{impl.DEFAULT_BASE_URL}/rates/EUR")


# TODO: more tests. An autouse fixture that clears the env and blocks the network saves repetition.
