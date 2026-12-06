import asyncio
import time

from exercise import build_graph


class FakeFetcher:
    """Async 'HTTP client': raises or hangs for the first `failures` calls, then answers."""

    def __init__(self, failures=0, exc=ConnectionError, hang=False, text=None):
        self.failures, self.exc, self.hang, self.text, self.calls = failures, exc, hang, text, 0

    async def __call__(self, query):
        self.calls += 1
        if self.calls <= self.failures:
            if self.hang:
                await asyncio.sleep(10)
            raise self.exc(f"attempt {self.calls} failed")
        return self.text or f"page about {query}"


class CountingSummarizer:
    def __init__(self):
        self.calls = 0

    def __call__(self, raw):
        self.calls += 1
        return raw.upper()


def run(fetcher, query="graphs", summarizer=None, graph=None):
    graph = graph or build_graph(fetcher, summarizer or CountingSummarizer())
    start = time.perf_counter()
    out = asyncio.run(graph.ainvoke({"query": query}))
    return out, time.perf_counter() - start


def test_transient_errors_are_retried():
    fetcher = FakeFetcher(failures=2)
    out, elapsed = run(fetcher)
    assert out["answer"] == "PAGE ABOUT GRAPHS" and "error" not in out
    assert fetcher.calls == 3
    assert elapsed < 0.5, "retries must be fast here: small initial_interval and jitter=False"


def test_exhausted_retries_go_to_the_error_handler():
    fetcher = FakeFetcher(failures=99)
    out, _ = run(fetcher)
    assert fetcher.calls == 3, "max_attempts counts the first try"
    assert out["error"] == "fetch: ConnectionError"
    assert out["answer"] == "no data", "the handler must route on to summarize"


def test_bugs_are_not_retried():
    fetcher = FakeFetcher(failures=99, exc=ValueError)
    out, _ = run(fetcher)
    assert fetcher.calls == 1, "a ValueError is a bug, not a blip: retrying can't fix it"
    assert out["error"] == "fetch: ValueError"


def test_hung_attempt_times_out_and_is_retried():
    fetcher = FakeFetcher(failures=1, hang=True)
    out, elapsed = run(fetcher)
    assert fetcher.calls == 2 and out["answer"] == "PAGE ABOUT GRAPHS"
    assert elapsed < 1.5, "the first attempt must be cut off by the node timeout"


def test_always_hanging_ends_in_the_handler():
    fetcher = FakeFetcher(failures=99, hang=True)
    out, elapsed = run(fetcher)
    assert out["error"] == "fetch: NodeTimeoutError"
    assert fetcher.calls == 3 and elapsed < 1.5


def test_summarize_is_cached_by_raw_text():
    summarizer = CountingSummarizer()
    graph = build_graph(FakeFetcher(text="same page"), summarizer)
    first, _ = run(None, "langgraph", graph=graph)
    second, _ = run(None, "LangGraph!", graph=graph)  # different query, same fetched text
    assert first["answer"] == second["answer"] == "SAME PAGE"
    assert summarizer.calls == 1, "the second run must hit the cache"
