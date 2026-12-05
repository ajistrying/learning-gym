"""Fetch many URLs concurrently: at most `limit` at a time, each with a timeout and retries."""
import asyncio
from collections.abc import Awaitable, Callable, Iterable

Fetch = Callable[[str], Awaitable[str]]
Sleep = Callable[[float], Awaitable[None]]

RETRYABLE = (ConnectionError, TimeoutError)


async def fetch_with_retry(fetch: Fetch, url: str, *, retries: int = 2, timeout: float = 1.0,
                           backoff: float = 0.5, sleep: Sleep = asyncio.sleep) -> str:
    for attempt in range(retries + 1):
        try:
            async with asyncio.timeout(timeout):
                return await fetch(url)
        except RETRYABLE:
            if attempt == retries:
                raise
            await sleep(backoff * 2 ** attempt)
    raise AssertionError("unreachable")


async def fetch_all(urls: Iterable[str], fetch: Fetch, *, limit: int = 5, retries: int = 2,
                    timeout: float = 1.0, backoff: float = 0.5,
                    sleep: Sleep = asyncio.sleep) -> dict[str, str | Exception]:
    if limit < 1:
        raise ValueError("limit must be >= 1")
    semaphore = asyncio.Semaphore(limit)

    async def one(url: str) -> str | Exception:
        async with semaphore:
            try:
                return await fetch_with_retry(fetch, url, retries=retries, timeout=timeout,
                                              backoff=backoff, sleep=sleep)
            except Exception as e:  # one failure must not cancel the others
                return e

    async with asyncio.TaskGroup() as tg:
        tasks = {url: tg.create_task(one(url)) for url in dict.fromkeys(urls)}
    return {url: task.result() for url, task in tasks.items()}
