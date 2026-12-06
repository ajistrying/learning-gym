"""Write tests for impl.fetch_all (read impl.py; the docstring is the spec).

Tests are `async def` functions; `pytestmark = pytest.mark.anyio` below makes anyio's pytest plugin
run each one in an event loop. (A plain `def` test calling `asyncio.run(...)` works too.)

Your `fetch` should be a fake you write: an async function that really awaits (asyncio.sleep) and
records what happened (how many calls were in flight, which finished, which were cancelled).

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
import asyncio

import pytest

from impl import fetch_all

pytestmark = pytest.mark.anyio


async def test_returns_one_result_per_url():
    async def fetch(url):
        return url.upper()

    assert await fetch_all(["a", "b"], fetch) == ["A", "B"]


# TODO: more tests. Start with a FakeFetch class that tracks in-flight calls and cancellations.
