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
    def writer(state: State) -> dict:
        prompt = f"Task: {state['task']}"
        if state.get("critique"):
            prompt += f"\n\nPrevious draft:\n{state['draft']}\n\nCritique:\n{state['critique']}"
        reply = model.invoke([SystemMessage(WRITER_PROMPT), HumanMessage(prompt)])
        return {"draft": reply.text, "iterations": state.get("iterations", 0) + 1}

    return writer


def make_critic(model):
    def critic(state: State) -> dict:
        prompt = f"Task: {state['task']}\n\nDraft:\n{state['draft']}"
        return {"critique": model.invoke([SystemMessage(CRITIC_PROMPT), HumanMessage(prompt)]).text}

    return critic


def make_router(max_iterations: int):
    def route(state: State) -> str:
        if state.get("critique", "").strip().upper().startswith("APPROVED"):
            return "end"
        return "end" if state.get("iterations", 0) >= max_iterations else "revise"

    return route


def build_graph(model, max_iterations: int = 3):
    builder = StateGraph(State)
    builder.add_node("writer", make_writer(model))
    builder.add_node("critic", make_critic(model))
    builder.add_edge(START, "writer")
    builder.add_edge("writer", "critic")
    builder.add_conditional_edges("critic", make_router(max_iterations), {"revise": "writer", "end": END})
    return builder.compile()


def write(model, task: str, max_iterations: int = 3) -> str:
    return build_graph(model, max_iterations).invoke({"task": task})["draft"]
