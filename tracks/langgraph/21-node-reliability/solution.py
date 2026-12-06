from typing import TypedDict

from langgraph.cache.memory import InMemoryCache
from langgraph.errors import NodeError, NodeTimeoutError
from langgraph.graph import END, START, StateGraph
from langgraph.types import CachePolicy, Command, RetryPolicy

FETCH_TIMEOUT = 0.1  # seconds per attempt

FETCH_RETRY = RetryPolicy(
    max_attempts=3,
    initial_interval=0.01,
    jitter=False,  # jitter adds up to a whole second per retry
    retry_on=(ConnectionError, NodeTimeoutError),
)


class State(TypedDict, total=False):
    query: str
    raw: str
    answer: str
    error: str


def fetch_failed(state: State, error: NodeError) -> Command:
    return Command(update={"raw": "", "error": f"{error.node}: {type(error.error).__name__}"}, goto="summarize")


def build_graph(fetcher, summarizer):
    async def fetch(state: State) -> dict:
        return {"raw": await fetcher(state["query"])}

    def summarize(state: State) -> dict:
        return {"answer": summarizer(state["raw"]) if state["raw"] else "no data"}

    builder = StateGraph(State)
    builder.add_node("fetch", fetch, retry_policy=FETCH_RETRY, timeout=FETCH_TIMEOUT, error_handler=fetch_failed)
    builder.add_node("summarize", summarize, cache_policy=CachePolicy(key_func=lambda s: s["raw"]))
    builder.add_edge(START, "fetch")
    builder.add_edge("fetch", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile(cache=InMemoryCache())
