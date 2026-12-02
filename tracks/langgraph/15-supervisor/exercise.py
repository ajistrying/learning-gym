from typing import Literal

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field

SUPERVISOR_PROMPT = (
    "You coordinate a programming tutor team: hint (nudges with a question), reviewer (critiques passing "
    "code), explainer (explains a concept). Pick who should act next, or FINISH once the learner has "
    "a useful answer."
)
SPECIALISTS = {
    "hint": "Give one short hint as a guiding question. Never write the solution.",
    "reviewer": "Review the code: design, naming, complexity. Be specific and brief.",
    "explainer": "Explain the concept the learner is stuck on, from first principles, briefly.",
}


class State(MessagesState):
    turns: int


class Route(BaseModel):
    """Who acts next."""

    next: Literal["hint", "reviewer", "explainer", "FINISH"] = Field(description="Next specialist, or FINISH")


def make_specialist(model, name: str, system_prompt: str):
    raise NotImplementedError


def make_supervisor(model, max_turns: int):
    raise NotImplementedError


def build_graph(model, max_turns: int = 3):
    raise NotImplementedError
