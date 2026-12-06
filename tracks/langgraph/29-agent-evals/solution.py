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
    try:
        messages = graph.invoke({"messages": [HumanMessage(question)]}, {"recursion_limit": 25})["messages"]
    except Exception as e:  # one broken case is a failed case, not a crashed eval run
        return {"answer": "", "trajectory": [], "steps": 0, "error": repr(e)}
    ais = [m for m in messages if isinstance(m, AIMessage)]
    return {
        "answer": ais[-1].text if ais else "",
        "trajectory": [c["name"] for m in ais for c in m.tool_calls],
        "steps": len(ais),
        "error": None,
    }


def check_answer(case: Case, run: dict) -> bool:
    return case.expected.lower() in run["answer"].lower()


def check_trajectory(case: Case, run: dict) -> bool:
    return run["trajectory"] == case.tools and run["steps"] <= case.max_steps


def judge(judge_model, case: Case, run: dict) -> Score:
    grader = judge_model.with_structured_output(Score)
    prompt = f"Question: {case.input}\nReference: {case.expected}\nAnswer: {run['answer']}"
    return grader.invoke([SystemMessage(RUBRIC), HumanMessage(prompt)])


def evaluate(graph, cases: list[Case], judge_model, judge_threshold: int = 4) -> dict:
    results = []
    for case in cases:
        run = run_agent(graph, case.input)
        score = judge(judge_model, case, run)
        answer_ok, trajectory_ok = check_answer(case, run), check_trajectory(case, run)
        judge_ok = min(score.correctness, score.groundedness) >= judge_threshold
        results.append({"id": case.id, "run": run, "answer_ok": answer_ok, "trajectory_ok": trajectory_ok,
                        "judge": score.model_dump(), "passed": answer_ok and trajectory_ok and judge_ok})
    n = len(results)
    metrics = {
        "n": n,
        "pass_rate": sum(r["passed"] for r in results) / n,
        "answer_accuracy": sum(r["answer_ok"] for r in results) / n,
        "trajectory_accuracy": sum(r["trajectory_ok"] for r in results) / n,
        "mean_correctness": sum(r["judge"]["correctness"] for r in results) / n,
    }
    return {"results": results, "metrics": metrics}


def compare(baseline: dict, candidate: dict, tolerance: float = 0.05) -> dict:
    delta = candidate["metrics"]["pass_rate"] - baseline["metrics"]["pass_rate"]
    before = {r["id"]: r["passed"] for r in baseline["results"]}
    newly_failing = [r["id"] for r in candidate["results"] if before.get(r["id"]) and not r["passed"]]
    return {"pass_rate_delta": delta, "regressed": delta < -tolerance, "newly_failing": newly_failing}
