from dataclasses import dataclass, field

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, Field

RUBRIC = (
    "You grade an assistant's answer against a reference. Score 1-5 for correctness (does it agree with "
    "the reference?) and 1-5 for groundedness (does it avoid claims the reference does not support?). "
    "Explain briefly, then give the scores."
)


@dataclass
class Case:
    id: str
    input: str
    expected: str                                   # must appear in the final answer (case-insensitive)
    tools: list[str] = field(default_factory=list)  # expected tool calls, in order
    max_steps: int = 4                              # model calls allowed


GOLDEN = [
    Case("langgraph-def", "What is LangGraph?", "stateful", ["search"]),
    Case("python-release", "When was Python 3.12 released?", "2023", ["search"]),
    Case("arithmetic", "What is 6 * 7?", "42", ["calculator"]),
    Case("react-def", "What is ReAct?", "reasoning", ["search"]),
    Case("greeting", "Say hello", "hello", []),
]


class Score(BaseModel):
    """Rubric scores for one answer."""

    reasoning: str = Field(description="One or two sentences justifying the scores")
    correctness: int = Field(ge=1, le=5)
    groundedness: int = Field(ge=1, le=5)


def run_agent(graph, question: str) -> dict:
    raise NotImplementedError


def check_answer(case: Case, run: dict) -> bool:
    raise NotImplementedError


def check_trajectory(case: Case, run: dict) -> bool:
    raise NotImplementedError


def judge(judge_model, case: Case, run: dict) -> Score:
    raise NotImplementedError


def evaluate(graph, cases: list[Case], judge_model, judge_threshold: int = 4) -> dict:
    raise NotImplementedError


def compare(baseline: dict, candidate: dict, tolerance: float = 0.05) -> dict:
    raise NotImplementedError
