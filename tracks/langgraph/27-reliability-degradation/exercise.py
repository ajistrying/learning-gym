from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.errors import NodeError, NodeTimeoutError
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy

ANSWER_PROMPT = "Answer the question using only the provided documents. Cite nothing you were not given."
DEGRADED_PROMPT = (
    "Search is unavailable right now. Answer briefly from general knowledge, and say that the answer "
    "could not be checked against sources."
)
DEGRADED_NOTE = "[degraded: search unavailable] "


class TransientError(Exception):
    """A failure worth retrying: rate limit (429), overloaded (529), 5xx, dropped connection."""


class State(TypedDict, total=False):
    request_id: str
    question: str
    docs: list[str]
    degraded: bool
    answer: str


def is_transient(exc: BaseException) -> bool:
    raise NotImplementedError


def with_fallback(primary, fallback):
    raise NotImplementedError


def degrade(state: State, error: NodeError) -> Command:
    raise NotImplementedError


def build_graph(primary, fallback, search, provider, *, checkpointer=None, tool_timeout: float = 1.0,
                max_attempts: int = 3):
    raise NotImplementedError
