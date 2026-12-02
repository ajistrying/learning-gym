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


def _too_long(body: str) -> bool:
    return len(body.strip("\n").splitlines()) > MAX_CODE_LINES


def find_violations(text: str) -> list[str]:
    problems = [f"code block of {len(b.strip(chr(10)).splitlines())} lines (max {MAX_CODE_LINES}): "
                "describe the idea instead of writing the code" for b in code_blocks(text) if _too_long(b)]
    if "?" not in text:
        problems.append("no guiding question: end with a question for the learner")
    return problems


def redact(text: str) -> str:
    out = FENCE.sub(lambda m: REDACTED if _too_long(m.group(1)) else m.group(0), text)
    return out if "?" in out else out.rstrip() + "\n\n" + FALLBACK_QUESTION


def guard(state: TutorState) -> Command:
    draft = state["draft"]
    problems = find_violations(draft)
    if not problems:
        return Command(goto="supervisor", update={"final": draft})
    if state.get("attempts", 0) < MAX_HINT_ATTEMPTS:
        return Command(goto="hint", update={"feedback": "\n".join(f"- {p}" for p in problems)})
    return Command(goto="supervisor", update={"final": redact(draft)})


# ---------- supervisor + wiring ----------

def supervisor(state: TutorState) -> Command:
    mode = state.get("mode")
    if state.get("final"):
        return Command(goto=END)
    if mode == "hint":
        return Command(goto="hint" if state.get("diagnosis") else "diagnose")
    if mode == "review":
        return Command(goto="reviewer")
    raise ValueError(f"unknown tutor mode {mode!r} (expected 'hint' or 'review')")


def build_tutor(model):
    builder = StateGraph(TutorState)
    builder.add_node("supervisor", supervisor)
    builder.add_node("diagnose", make_diagnose(model))
    builder.add_node("hint", make_hint(model))
    builder.add_node("guard", guard)
    builder.add_node("reviewer", make_reviewer(model))
    builder.add_edge(START, "supervisor")
    builder.add_edge("diagnose", "supervisor")
    builder.add_edge("hint", "guard")
    builder.add_edge("reviewer", "supervisor")
    return builder.compile()


def run_tutor(mode: str, lesson: str, code: str, test_output: str, model) -> str:
    state = build_tutor(model).invoke(
        {"mode": mode, "lesson": lesson, "code": code, "test_output": test_output},
        {"recursion_limit": 20},
    )
    return state["final"]
