import operator
from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

SPLIT_PROMPT = "Split the research question into 2-4 independent sub-topics."
RESEARCH_PROMPT = "Research one sub-topic of the question. Reply with 2-3 factual sentences."
REPORT_PROMPT = "Combine the notes into a short report that answers the question."


class State(TypedDict, total=False):
    question: str
    subtopics: list[str]
    notes: Annotated[list[str], operator.add]
    report: str


class TopicState(TypedDict):
    question: str
    topic: str


class Topics(BaseModel):
    """Independent sub-topics of a research question."""

    topics: list[str] = Field(description="2-4 sub-topics")


def make_splitter(model):
    splitter = model.with_structured_output(Topics)

    def split(state: State) -> dict:
        result = splitter.invoke([SystemMessage(SPLIT_PROMPT), HumanMessage(state["question"])])
        return {"subtopics": [t.strip() for t in result.topics if t.strip()][:4] or [state["question"]]}

    return split


def fan_out(state: State) -> list[Send]:
    return [Send("research", {"question": state["question"], "topic": t}) for t in state["subtopics"]]


def make_researcher(model):
    def research(state: TopicState) -> dict:
        prompt = f"Question: {state['question']}\nSub-topic: {state['topic']}"
        reply = model.invoke([SystemMessage(RESEARCH_PROMPT), HumanMessage(prompt)])
        return {"notes": [f"## {state['topic']}\n{reply.text}"]}

    return research


def make_reporter(model):
    def write_report(state: State) -> dict:
        prompt = f"Question: {state['question']}\n\n" + "\n\n".join(sorted(state["notes"]))
        return {"report": model.invoke([SystemMessage(REPORT_PROMPT), HumanMessage(prompt)]).text}

    return write_report


def build_graph(model):
    builder = StateGraph(State)
    builder.add_node("split", make_splitter(model))
    builder.add_node("research", make_researcher(model))
    builder.add_node("write_report", make_reporter(model))
    builder.add_edge(START, "split")
    builder.add_conditional_edges("split", fan_out, ["research"])
    builder.add_edge("research", "write_report")
    builder.add_edge("write_report", END)
    return builder.compile()
