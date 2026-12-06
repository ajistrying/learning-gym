from typing import TypedDict

from langgraph.graph import END, START, StateGraph

STOPWORDS = {"a", "an", "the", "is", "are", "what", "how", "do", "does", "i", "in", "of", "to", "why"}


class InputState(TypedDict):
    question: str


class OutputState(TypedDict):
    answer: str
    keyword_count: int


class OverallState(TypedDict, total=False):
    question: str
    normalized: str
    answer: str
    keyword_count: int


class PrivateState(TypedDict):
    keywords: list[str]


def normalize(state: InputState) -> dict:
    raise NotImplementedError


def extract(state: OverallState) -> dict:
    raise NotImplementedError


def compose(state) -> dict:
    # TODO: annotate `state` so this node reads the private channel
    raise NotImplementedError


def build_graph():
    # TODO: StateGraph(OverallState, input_schema=..., output_schema=...), wire normalize -> extract -> compose
    raise NotImplementedError
