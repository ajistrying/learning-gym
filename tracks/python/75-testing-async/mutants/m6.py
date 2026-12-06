"""Concurrent fetching with a limit and timeouts. Read-only: you write tests for this in exercise.py."""
import asyncio
from collections.abc import Awaitable, Callable, Sequence


async def fetch_all(urls: Sequence[str], fetch: Callable[[str], Awaitable[str]], *,
                    limit: int = 3, timeout: float = 1.0) -> list[str | None]:
    """Call `await fetch(url)` for every url and return the results in the SAME order as `urls`.

    - At most `limit` fetches run at the same time, and up to `limit` do run concurrently
      (it is not sequential). `limit` must be >= 1, otherwise ValueError.
    - `timeout` is in seconds and applies to each fetch on its own. A fetch that takes longer is
      cancelled and its slot in the result is None; the other results are unaffected.
    - Any other exception from a fetch propagates out of fetch_all unchanged.
    - When fetch_all returns or raises, no fetch it started is still running: on an error, the
      fetches still in flight are cancelled (and have finished cancelling) before it raises.
    """
    if limit < 1:
        raise ValueError(f"limit must be >= 1, got {limit}")
    sem = asyncio.Semaphore(limit)

    async def one(url: str) -> str | None:
        async with sem:
            try:
                task = asyncio.ensure_future(fetch(url))
                done, _ = await asyncio.wait({task}, timeout=timeout)
                return task.result() if done else None
            except TimeoutError:
                return None

    tasks = [asyncio.create_task(one(url)) for url in urls]
    try:
        return list(await asyncio.gather(*tasks))
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
