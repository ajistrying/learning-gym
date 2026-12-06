from typing import TypedDict

from langgraph.cache.memory import InMemoryCache
from langgraph.errors import NodeError, NodeTimeoutError
from langgraph.graph import END, START, StateGraph
from langgraph.types import CachePolicy, Command, RetryPolicy

FETCH_TIMEOUT = 0.1  # seconds per attempt

FETCH_RETRY = None  # TODO: a RetryPolicy (see the lesson for the exact settings)


class State(TypedDict, total=False):
    query: str
    raw: str
    answer: str
    error: str


def fetch_failed(state: State, error: NodeError) -> Command:
    raise NotImplementedError


def build_graph(fetcher, summarizer):
    async def fetch(state: State) -> dict:
        return {"raw": await fetcher(state["query"])}

    def summarize(state: State) -> dict:
        return {"answer": summarizer(state["raw"]) if state["raw"] else "no data"}

    # TODO: add both nodes with their policies, wire START -> fetch -> summarize -> END,
    # and compile with a cache backend
    raise NotImplementedError
