import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


def merge_unique(left: list | None, right: list | None) -> list:
    raise NotImplementedError


class State(TypedDict):
    # TODO: add reducers with Annotated[...] (see lesson.md)
    text: str
    log: list[str]
    total: int
    tags: list[str]


def spell_check(state: State) -> dict:
    raise NotImplementedError


def word_stats(state: State) -> dict:
    raise NotImplementedError


def join(state: State) -> dict:
    raise NotImplementedError


def build_graph():
    raise NotImplementedError
