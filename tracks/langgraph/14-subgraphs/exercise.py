from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

EXPLAIN_PROMPT = "Explain in one sentence, for a learner, what this failing test output means. Do not give the fix."


class DiagnoseState(TypedDict, total=False):
    test_output: str
    error_kind: str
    summary: str


class SharedState(TypedDict, total=False):
    lesson: str
    test_output: str
    error_kind: str
    summary: str


class TutorState(TypedDict, total=False):
    lesson: str
    code: str
    test_output: str
    diagnosis: str


def classify_error(test_output: str) -> str:
    raise NotImplementedError


def build_diagnoser(model):
    raise NotImplementedError


def build_tutor_shared(model):
    raise NotImplementedError


def build_tutor_wrapped(model):
    raise NotImplementedError
