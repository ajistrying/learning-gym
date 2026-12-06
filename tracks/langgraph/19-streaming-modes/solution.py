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
    writer = get_stream_writer()
    docs, chunks = state["docs"], []
    for i, doc in enumerate(docs, 1):
        chunks += [s.strip() for s in doc.split(".") if s.strip()]
        writer({"stage": "split", "done": i, "total": len(docs)})
    return {"chunks": chunks}


def make_summarizer(model):
    def summarize(state: State) -> dict:
        reply = model.invoke([SystemMessage(SUMMARY_PROMPT), HumanMessage("\n".join(state["chunks"]))])
        get_stream_writer()({"stage": "summarize", "done": 1, "total": 1})
        return {"summary": reply.text}

    return summarize


def build_pipeline(model):
    builder = StateGraph(State)
    builder.add_node("split", split)
    builder.add_node("summarize", make_summarizer(model))
    builder.add_edge(START, "split")
    builder.add_edge("split", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile()


def node_order(graph, inputs: dict) -> list[str]:
    return [name for update in graph.stream(inputs, stream_mode="updates") for name in update]


def run_with_progress(graph, inputs: dict, on_progress: Callable[[dict], None]) -> dict:
    final = {}
    for mode, chunk in graph.stream(inputs, stream_mode=["custom", "values"]):
        if mode == "custom":
            on_progress(chunk)
        else:
            final = chunk
    return final


def stream_tokens(graph, inputs: dict) -> list[str]:
    return [
        chunk.text
        for chunk, metadata in graph.stream(inputs, stream_mode="messages")
        if metadata["langgraph_node"] == "summarize"
    ]
