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
        prompt = f"Error kind: {state['error_kind']}\n\nTest output:\n{state['test_output']}"
        return {"summary": model.invoke([SystemMessage(EXPLAIN_PROMPT), HumanMessage(prompt)]).text}

    builder = StateGraph(DiagnoseState)
    builder.add_node("classify", classify)
    builder.add_node("explain", explain)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "explain")
    builder.add_edge("explain", END)
    return builder.compile()


def build_tutor_shared(model):
    builder = StateGraph(SharedState)
    builder.add_node("diagnose", build_diagnoser(model))
    builder.add_edge(START, "diagnose")
    builder.add_edge("diagnose", END)
    return builder.compile()


def build_tutor_wrapped(model):
    child = build_diagnoser(model)

    def diagnose(state: TutorState) -> dict:
        out = child.invoke({"test_output": state["test_output"]})
        return {"diagnosis": f"{out['error_kind']}: {out['summary']}"}

    builder = StateGraph(TutorState)
    builder.add_node("diagnose", diagnose)
    builder.add_edge(START, "diagnose")
    builder.add_edge("diagnose", END)
    return builder.compile()
