from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    text: str
    words: list[str]
    count: int


def normalize(state: State) -> dict:
    raise NotImplementedError


def tokenize(state: State) -> dict:
    raise NotImplementedError


def count(state: State) -> dict:
    raise NotImplementedError


def build_graph():
    # TODO: StateGraph(State), add the three nodes, wire START -> ... -> END, compile
    raise NotImplementedError
