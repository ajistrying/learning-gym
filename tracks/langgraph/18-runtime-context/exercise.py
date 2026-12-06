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
    raise NotImplementedError


def build_graph(checkpointer=None):
    # TODO: StateGraph(State, context_schema=...), one node "respond", compile with the checkpointer
    raise NotImplementedError


def ask(graph, question: str, context: Context, thread_id: str | None = None) -> str:
    raise NotImplementedError
