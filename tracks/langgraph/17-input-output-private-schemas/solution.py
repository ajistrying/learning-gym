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
    return {"normalized": " ".join(state["question"].lower().replace("?", " ").split())}


def extract(state: OverallState) -> dict:
    return {"keywords": [w for w in state["normalized"].split() if w not in STOPWORDS]}


def compose(state: PrivateState) -> dict:
    kws = state["keywords"]
    return {"answer": f"You asked about: {', '.join(kws)}", "keyword_count": len(kws)}


def build_graph():
    builder = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
    builder.add_node("normalize", normalize)
    builder.add_node("extract", extract)
    builder.add_node("compose", compose)
    builder.add_edge(START, "normalize")
    builder.add_edge("normalize", "extract")
    builder.add_edge("extract", "compose")
    builder.add_edge("compose", END)
    return builder.compile()
