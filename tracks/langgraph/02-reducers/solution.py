import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


def merge_unique(left: list | None, right: list | None) -> list:
    out = list(left or [])
    for item in right or []:
        if item not in out:
            out.append(item)
    return out


class State(TypedDict):
    text: str
    log: Annotated[list[str], operator.add]
    total: Annotated[int, operator.add]
    tags: Annotated[list[str], merge_unique]


def spell_check(state: State) -> dict:
    tags = ["checked"] + (["typo"] if "teh" in state["text"] else [])
    return {"log": ["spell_check"], "total": 1, "tags": tags}


def word_stats(state: State) -> dict:
    return {"log": ["word_stats"], "total": len(state["text"].split()), "tags": ["checked", "stats"]}


def join(state: State) -> dict:
    return {"log": ["join"]}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("spell_check", spell_check)
    builder.add_node("word_stats", word_stats)
    builder.add_node("join", join)
    builder.add_edge(START, "spell_check")
    builder.add_edge(START, "word_stats")
    builder.add_edge(["spell_check", "word_stats"], "join")
    builder.add_edge("join", END)
    return builder.compile()
