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
    raise NotImplementedError


def make_researcher(model):
    raise NotImplementedError


def make_reporter(model):
    raise NotImplementedError


def build_graph(model):
    raise NotImplementedError
