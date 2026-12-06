from dataclasses import dataclass
from typing import Any, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime


@dataclass
class Context:
    user_id: str
    model: Any
    max_words: int = 20


class State(TypedDict, total=False):
    question: str
    answer: str


def system_prompt(ctx: Context) -> str:
    return f"You are helping user {ctx.user_id}. Answer in at most {ctx.max_words} words."


def respond(state: State, runtime: Runtime[Context]) -> dict:
    ctx = runtime.context
    reply = ctx.model.invoke([SystemMessage(system_prompt(ctx)), HumanMessage(state["question"])])
    return {"answer": " ".join(reply.text.split()[: ctx.max_words])}


def build_graph(checkpointer=None):
    builder = StateGraph(State, context_schema=Context)
    builder.add_node("respond", respond)
    builder.add_edge(START, "respond")
    builder.add_edge("respond", END)
    return builder.compile(checkpointer=checkpointer)


def ask(graph, question: str, context: Context, thread_id: str | None = None) -> str:
    config = {"configurable": {"thread_id": thread_id}} if thread_id else None
    return graph.invoke({"question": question}, config, context=context)["answer"]
