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


class Plan(BaseModel):
    """A short, ordered research plan."""

    steps: list[str] = Field(description="Concrete research steps, in order")


def make_planner(model, max_steps: int = MAX_STEPS):
    planner = model.with_structured_output(Plan)

    def plan(state: State) -> dict:
        result = planner.invoke([SystemMessage(PLANNER_PROMPT), HumanMessage(state["question"])])
        steps = [s.strip() for s in result.steps if s.strip()][:max_steps]
        return {"plan": steps or [state["question"]]}

    return plan


def build_graph(model):
    builder = StateGraph(State)
    builder.add_node("planner", make_planner(model))
    builder.add_edge(START, "planner")
    builder.add_edge("planner", END)
    return builder.compile()
