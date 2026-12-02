"""The gym tutor: a supervisor graph over diagnose / hint / reviewer specialists, with a hint guard."""
import re
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

MAX_CODE_LINES = 3
MAX_HINT_ATTEMPTS = 2
REDACTED = "_(code removed: try writing this part yourself)_"
FALLBACK_QUESTION = "What is the smallest change that would make the first failing assertion pass?"

EXPLAIN_PROMPT = "Explain in one sentence, for a learner, what this failing test output means. Do not give the fix."
HINT_PROMPT = (
    "You are a patient programming tutor. Give ONE short hint that nudges the learner toward the next step, "
    "ending with a guiding question. Never write the solution; at most a tiny snippet of "
    f"{MAX_CODE_LINES} lines. Reply in markdown."
)
REVIEW_PROMPT = (
    "You are a senior engineer reviewing a learner's passing solution. Critique design, naming, "
    "simplicity and edge cases. Be specific and brief. Reply in markdown."
)


class TutorState(TypedDict, total=False):
    mode: str
    lesson: str
    code: str
    test_output: str
    diagnosis: str
    draft: str
    feedback: str
    attempts: int
    final: str


# ---------- diagnose: the subgraph from stage 14 ----------

class DiagnoseState(TypedDict, total=False):
    test_output: str
    error_kind: str
    summary: str


def classify_error(test_output: str) -> str:
    if "SyntaxError" in test_output:
        return "syntax"
    if "ImportError" in test_output or "ModuleNotFoundError" in test_output:
        return "import"
    if "NotImplementedError" in test_output:
        return "not_started"
    if "AssertionError" in test_output or "assert " in test_output:
        return "wrong_result"
    return "other"


def build_diagnoser(model):
    def classify(state: DiagnoseState) -> dict:
        return {"error_kind": classify_error(state["test_output"])}

    def explain(state: DiagnoseState) -> dict:
        prompt = f"Error kind: {state['error_kind']}\n\nTest output:\n{state['test_output'][-3000:]}"
        return {"summary": model.invoke([SystemMessage(EXPLAIN_PROMPT), HumanMessage(prompt)]).text}

    builder = StateGraph(DiagnoseState)
    builder.add_node("classify", classify)
    builder.add_node("explain", explain)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "explain")
    builder.add_edge("explain", END)
    return builder.compile()


def make_diagnose(model):
    child = build_diagnoser(model)

    def diagnose(state: TutorState) -> dict:
        out = child.invoke({"test_output": state.get("test_output", "")})
        return {"diagnosis": f"{out['error_kind']}: {out['summary']}"}

    return diagnose


# ---------- specialists ----------

def _context(state: TutorState) -> str:
    return (f"## Lesson\n{state.get('lesson', '')}\n\n## Learner code\n```python\n{state.get('code', '')}\n```\n\n"
            f"## Test output\n{state.get('test_output', '')[-3000:]}")


def make_hint(model):
    def hint(state: TutorState) -> dict:
        prompt = _context(state) + f"\n\n## Diagnosis\n{state.get('diagnosis', '')}"
        if state.get("feedback"):
            prompt += f"\n\n## Your previous hint was rejected\n{state['feedback']}\nTry again."
        reply = model.invoke([SystemMessage(HINT_PROMPT), HumanMessage(prompt)])
        return {"draft": reply.text, "attempts": state.get("attempts", 0) + 1}

    return hint


def make_reviewer(model):
    def reviewer(state: TutorState) -> dict:
        return {"final": model.invoke([SystemMessage(REVIEW_PROMPT), HumanMessage(_context(state))]).text}

    return reviewer


# ---------- guard ----------

FENCE = re.compile(r"```[^\n]*\n(.*?)(?:```|\Z)", re.DOTALL)


def code_blocks(text: str) -> list[str]:
    return FENCE.findall(text)


def find_violations(text: str) -> list[str]:
    raise NotImplementedError


def redact(text: str) -> str:
    raise NotImplementedError


def guard(state: TutorState) -> Command:
    raise NotImplementedError


# ---------- supervisor + wiring ----------

def supervisor(state: TutorState) -> Command:
    raise NotImplementedError


def build_tutor(model):
    raise NotImplementedError


def run_tutor(mode: str, lesson: str, code: str, test_output: str, model) -> str:
    raise NotImplementedError
