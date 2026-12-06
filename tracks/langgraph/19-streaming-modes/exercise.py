from typing import Callable, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

SUMMARY_PROMPT = "Summarize these notes in one sentence."


class State(TypedDict, total=False):
    docs: list[str]
    chunks: list[str]
    summary: str


def split(state: State) -> dict:
    raise NotImplementedError


def make_summarizer(model):
    def summarize(state: State) -> dict:
        raise NotImplementedError

    return summarize


def build_pipeline(model):
    raise NotImplementedError


def node_order(graph, inputs: dict) -> list[str]:
    raise NotImplementedError


def run_with_progress(graph, inputs: dict, on_progress: Callable[[dict], None]) -> dict:
    raise NotImplementedError


def stream_tokens(graph, inputs: dict) -> list[str]:
    raise NotImplementedError
