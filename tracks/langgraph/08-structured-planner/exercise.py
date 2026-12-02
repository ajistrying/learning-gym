from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

MAX_STEPS = 4
PLANNER_PROMPT = (
    "You are a research planner. Break the user's question into at most "
    f"{MAX_STEPS} short, concrete research steps. Do not answer the question."
)


class State(TypedDict, total=False):
    question: str
    plan: list[str]


# TODO: class Plan(BaseModel): ...


def make_planner(model, max_steps: int = MAX_STEPS):
    raise NotImplementedError


def build_graph(model):
    raise NotImplementedError
