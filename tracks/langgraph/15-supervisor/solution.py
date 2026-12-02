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
    def specialist(state: State) -> dict:
        reply = model.invoke([SystemMessage(system_prompt), *state["messages"]])
        return {"messages": [AIMessage(reply.text, name=name)]}

    return specialist


def make_supervisor(model, max_turns: int):
    router = model.with_structured_output(Route)

    def supervisor(state: State) -> Command:
        turns = state.get("turns", 0)
        if turns >= max_turns:
            return Command(goto=END)
        route = router.invoke([SystemMessage(SUPERVISOR_PROMPT), *state["messages"]])
        if route.next == "FINISH":
            return Command(goto=END)
        return Command(goto=route.next, update={"turns": turns + 1})

    return supervisor


def build_graph(model, max_turns: int = 3):
    builder = StateGraph(State)
    builder.add_node("supervisor", make_supervisor(model, max_turns))
    for name, prompt in SPECIALISTS.items():
        builder.add_node(name, make_specialist(model, name, prompt))
        builder.add_edge(name, "supervisor")
    builder.add_edge(START, "supervisor")
    return builder.compile()
