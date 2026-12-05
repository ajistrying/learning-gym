"""Fetch many URLs concurrently: at most `limit` at a time, each with a timeout and retries.

`fetch` and `sleep` are injected so tests run with fakes: no network, no real waiting.
"""
import asyncio
from collections.abc import Awaitable, Callable, Iterable

Fetch = Callable[[str], Awaitable[str]]
Sleep = Callable[[float], Awaitable[None]]

RETRYABLE = (ConnectionError, TimeoutError)


async def fetch_with_retry(fetch: Fetch, url: str, *, retries: int = 2, timeout: float = 1.0,
                           backoff: float = 0.5, sleep: Sleep = asyncio.sleep) -> str:
    raise NotImplementedError


async def fetch_all(urls: Iterable[str], fetch: Fetch, *, limit: int = 5, retries: int = 2,
                    timeout: float = 1.0, backoff: float = 0.5,
                    sleep: Sleep = asyncio.sleep) -> dict[str, str | Exception]:
    raise NotImplementedError
