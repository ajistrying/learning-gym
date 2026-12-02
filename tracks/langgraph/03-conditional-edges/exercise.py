import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    n: int
    steps: int
    path: Annotated[list[int], operator.add]
    max_steps: int | None


def step(state: State) -> dict:
    raise NotImplementedError


def should_continue(state: State) -> Literal["step", "done"]:
    raise NotImplementedError


def build_graph():
    raise NotImplementedError


def run(n: int, max_steps: int | None = None, recursion_limit: int = 25) -> dict:
    raise NotImplementedError
