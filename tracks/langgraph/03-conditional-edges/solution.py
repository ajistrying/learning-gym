import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    n: int
    steps: int
    path: Annotated[list[int], operator.add]
    max_steps: int | None


def step(state: State) -> dict:
    n = state["n"]
    nxt = n // 2 if n % 2 == 0 else 3 * n + 1
    return {"n": nxt, "steps": state["steps"] + 1, "path": [nxt]}


def should_continue(state: State) -> Literal["step", "done"]:
    if state["n"] == 1:
        return "done"
    if state.get("max_steps") is not None and state["steps"] >= state["max_steps"]:
        return "done"
    return "step"


def build_graph():
    builder = StateGraph(State)
    builder.add_node("step", step)
    routes = {"step": "step", "done": END}
    builder.add_conditional_edges(START, should_continue, routes)
    builder.add_conditional_edges("step", should_continue, routes)
    return builder.compile()


def run(n: int, max_steps: int | None = None, recursion_limit: int = 25) -> dict:
    return build_graph().invoke(
        {"n": n, "steps": 0, "path": [n], "max_steps": max_steps},
        {"recursion_limit": recursion_limit},
    )
