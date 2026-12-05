# asyncio: bounded concurrency with timeouts and retries

**Why this exists.** "Fetch these 500 URLs / call this API for 500 users" is a classic job exercise
and a classic production incident. Sequential is too slow. `gather` on all 500 at once hammers the
server, exhausts sockets, and one hung request stalls everything. The grown-up version has three
knobs: **how many at once**, **how long to wait**, and **what to retry**.

**First principles**
- `async def` functions run on one thread; `await` is where a task *yields* so others can run.
  Concurrency comes from many tasks waiting on I/O at the same time.
- **Structured concurrency**: `async with asyncio.TaskGroup() as tg: tg.create_task(...)` waits
  for every task before the block ends. (If a task raises, the group cancels the rest, so catch
  per-item errors *inside* each task when one failure must not kill the batch.)
- **Bound it**: `asyncio.Semaphore(limit)`; each task does `async with semaphore:` around its work.
  At most `limit` tasks are inside at once; the rest wait their turn.
- **Timeouts**: `async with asyncio.timeout(seconds):` cancels the awaited work and raises
  `TimeoutError`. Never let one hung call block the batch.
- **Retries**: only for *transient* errors (`ConnectionError`, `TimeoutError`). A `ValueError`
  (bad URL) will fail again, so retrying just wastes time. Wait longer each time (exponential
  backoff: `backoff * 2**attempt`) so a struggling server gets room to recover.
- **Testability**: inject `fetch` and `sleep`. Tests pass a fake fetch that counts how many calls
  are active at once, and a fake sleep that records delays instead of waiting.

**Arjan's angle:** same design rules as synchronous code: small functions with one job
(`fetch_with_retry` knows nothing about batches; `fetch_all` knows nothing about backoff), and
dependencies passed in rather than hard-coded.

## Your task (`exercise.py`)
1. `async fetch_with_retry(fetch, url, *, retries=2, timeout=1.0, backoff=0.5, sleep=asyncio.sleep) -> str`
   - Make up to `retries + 1` attempts. Each attempt is limited to `timeout` seconds.
   - On a `ConnectionError` or `TimeoutError`: if attempts remain, `await sleep(backoff * 2**attempt)`
     (attempt is 0-based, so delays go `backoff, 2*backoff, 4*backoff, ...`) and try again;
     otherwise re-raise it.
   - Any other exception propagates immediately, without retrying.
2. `async fetch_all(urls, fetch, *, limit=5, retries=2, timeout=1.0, backoff=0.5, sleep=asyncio.sleep) -> dict[str, str | Exception]`
   - `ValueError` if `limit < 1`.
   - Runs `fetch_with_retry` for every URL concurrently, with **at most `limit` in flight**.
   - Returns `{url: body}` or `{url: the exception}` for URLs that ultimately failed. One failure
     never cancels the others.
   - Keys are in the order of `urls`; a duplicate URL is fetched once.

## How this connects
- **12-dependency-injection**: `fetch` and `sleep` are injected, exactly like the clock before.
- **21-rate-limiter**: rate limiting caps requests *per second*; a semaphore caps requests *in
  flight*. Real clients often need both.
- **06-exceptions**: deciding which errors are transient (retry) and which are permanent (fail
  fast) is an exception-design question.
- **31-ports-and-adapters**: in a real service, `fetch` is an outbound port; this module is the
  resilient adapter around it.
