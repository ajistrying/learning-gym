from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

WRITER_PROMPT = "You write short, accurate research summaries. If given a critique, revise the draft to address it."
CRITIC_PROMPT = (
    "You review research summaries. If the draft fully answers the task, reply with exactly APPROVED. "
    "Otherwise list the concrete problems to fix."
)


class State(TypedDict, total=False):
    task: str
    draft: str
    critique: str
    iterations: int


def make_writer(model):
    raise NotImplementedError


def make_critic(model):
    raise NotImplementedError


def make_router(max_iterations: int):
    raise NotImplementedError


def build_graph(model, max_iterations: int = 3):
    raise NotImplementedError


def write(model, task: str, max_iterations: int = 3) -> str:
    raise NotImplementedError
