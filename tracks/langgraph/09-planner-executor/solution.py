import operator
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

MAX_STEPS = 4
PLANNER_PROMPT = (
    "You are a research planner. Break the user's question into at most "
    f"{MAX_STEPS} short, concrete research steps. Do not answer the question."
)
EXECUTOR_PROMPT = "You are a researcher. Carry out only the current step. Reply with a short finding."
SYNTH_PROMPT = "Write a concise, well-structured answer to the question using only the findings."


class State(TypedDict, total=False):
    question: str
    plan: list[str]
    past_steps: Annotated[list[tuple[str, str]], operator.add]
    answer: str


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


def format_findings(past_steps: list[tuple[str, str]]) -> str:
    return "\n".join(f"- {step}: {result}" for step, result in past_steps) or "(none yet)"


def make_executor(model):
    def execute(state: State) -> dict:
        done = state.get("past_steps", [])
        step = state["plan"][len(done)]
        prompt = (f"Question: {state['question']}\n"
                  f"Findings so far:\n{format_findings(done)}\n"
                  f"Current step: {step}")
        reply = model.invoke([SystemMessage(EXECUTOR_PROMPT), HumanMessage(prompt)])
        return {"past_steps": [(step, reply.text)]}

    return execute


def route(state: State) -> str:
    return "executor" if len(state.get("past_steps", [])) < len(state["plan"]) else "synthesize"


def make_synthesizer(model):
    def synthesize(state: State) -> dict:
        prompt = f"Question: {state['question']}\nFindings:\n{format_findings(state.get('past_steps', []))}"
        return {"answer": model.invoke([SystemMessage(SYNTH_PROMPT), HumanMessage(prompt)]).text}

    return synthesize


def build_graph(model):
    builder = StateGraph(State)
    builder.add_node("planner", make_planner(model))
    builder.add_node("executor", make_executor(model))
    builder.add_node("synthesize", make_synthesizer(model))
    builder.add_edge(START, "planner")
    builder.add_edge("planner", "executor")
    builder.add_conditional_edges("executor", route, {"executor": "executor", "synthesize": "synthesize"})
    builder.add_edge("synthesize", END)
    return builder.compile()
