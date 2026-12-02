from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    text: str
    words: list[str]
    count: int


def normalize(state: State) -> dict:
    return {"text": " ".join(state["text"].split()).lower()}


def tokenize(state: State) -> dict:
    return {"words": state["text"].split()}


def count(state: State) -> dict:
    return {"count": len(state["words"])}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("normalize", normalize)
    builder.add_node("tokenize", tokenize)
    builder.add_node("count", count)
    builder.add_edge(START, "normalize")
    builder.add_edge("normalize", "tokenize")
    builder.add_edge("tokenize", "count")
    builder.add_edge("count", END)
    return builder.compile()
