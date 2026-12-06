import re

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from agent import build_agent
from exercise import GOLDEN, RUBRIC, Case, check_answer, check_trajectory, compare, evaluate, judge, run_agent
from fakes import ScriptedChatModel


def call(name, args, id="c"):
    return {"name": name, "args": args, "id": id, "type": "tool_call"}


def policy(skip_search_for=(), loop_search_for=(), crash_on=()):
    """A scripted 'agent model'. v1 = policy(); variants plant specific bugs."""

    def respond(msgs):
        question = next(m.content for m in msgs if isinstance(m, HumanMessage))
        n_tools = sum(isinstance(m, ToolMessage) for m in msgs)
        if any(w in question for w in crash_on):
            raise RuntimeError("model API error")
        if any(w in question for w in loop_search_for) and n_tools < 4:
            return AIMessage("", tool_calls=[call("search", {"query": question}, f"s{n_tools}")])
        if n_tools:
            return msgs[-1].content
        if m := re.search(r"\d+ \* \d+", question):
            return AIMessage("", tool_calls=[call("calculator", {"expression": m.group()})])
        if "hello" in question.lower():
            return "Hello!"
        if any(w in question for w in skip_search_for):
            return "I believe that was in 2022."
        return AIMessage("", tool_calls=[call("search", {"query": question})])

    return respond


def agent(**bugs):
    return build_agent(ScriptedChatModel(respond=policy(**bugs)))


def fair_judge(low_groundedness_for=""):
    def respond(msgs):
        prompt = msgs[-1].content
        ref = re.search(r"Reference: (.*)", prompt).group(1)
        ans = re.search(r"Answer: (.*)", prompt, re.S).group(1)
        correct = 5 if ref.lower() in ans.lower() else 1
        grounded = 2 if low_groundedness_for and low_groundedness_for in prompt else 5
        args = {"reasoning": "compared with reference", "correctness": correct, "groundedness": grounded}
        return AIMessage("", tool_calls=[call("Score", args, "j")])

    return ScriptedChatModel(respond=respond)


class TestRunAndChecks:
    def test_run_agent_extracts_answer_trajectory_steps(self):
        run = run_agent(agent(), "When was Python 3.12 released?")
        assert run["trajectory"] == ["search"] and run["steps"] == 2 and "2023" in run["answer"]
        assert run["error"] is None

    def test_run_agent_survives_a_crashing_agent(self):
        run = run_agent(agent(crash_on=["LangGraph"]), "What is LangGraph?")
        assert run["answer"] == "" and run["trajectory"] == [] and "model API error" in run["error"]

    def test_check_answer_is_case_insensitive_substring(self):
        case = Case("x", "q", "Stateful")
        assert check_answer(case, {"answer": "LangGraph builds STATEFUL apps"})
        assert not check_answer(case, {"answer": "LangGraph builds graphs"})

    def test_check_trajectory_order_and_step_budget(self):
        case = Case("x", "q", "a", ["search", "calculator"], max_steps=3)
        assert check_trajectory(case, {"trajectory": ["search", "calculator"], "steps": 3})
        assert not check_trajectory(case, {"trajectory": ["calculator", "search"], "steps": 3}), "order matters"
        assert not check_trajectory(case, {"trajectory": ["search", "calculator"], "steps": 4}), "too many steps"


class TestJudge:
    def test_judge_uses_rubric_and_returns_structured_scores(self):
        model = fair_judge()
        score = judge(model, Case("x", "What is LangGraph?", "stateful"), {"answer": "A stateful graph library."})
        assert (score.correctness, score.groundedness) == (5, 5)
        system, human = model.calls[0][0], model.calls[0][-1]
        assert isinstance(system, SystemMessage) and system.content == RUBRIC
        assert "What is LangGraph?" in human.content and "stateful" in human.content
        assert "A stateful graph library." in human.content
        assert model.bound_tools == ["Score"]


class TestEvaluate:
    def test_v1_passes_the_golden_set(self):
        report = evaluate(agent(), GOLDEN, fair_judge())
        assert report["metrics"]["pass_rate"] == 1.0 and report["metrics"]["n"] == len(GOLDEN)
        assert [r["id"] for r in report["results"]] == [c.id for c in GOLDEN]

    def test_judge_can_fail_a_case_the_checks_pass(self):
        report = evaluate(agent(), GOLDEN, fair_judge(low_groundedness_for="ReAct"))
        failed = [r["id"] for r in report["results"] if not r["passed"]]
        assert failed == ["react-def"]
        react = next(r for r in report["results"] if r["id"] == "react-def")
        assert react["answer_ok"] and react["trajectory_ok"] and react["judge"]["groundedness"] == 2
        assert report["metrics"]["answer_accuracy"] == 1.0 and report["metrics"]["pass_rate"] == 0.8

    def test_runaway_loop_fails_on_trajectory(self):
        report = evaluate(agent(loop_search_for=["ReAct"]), GOLDEN, fair_judge())
        react = next(r for r in report["results"] if r["id"] == "react-def")
        assert react["answer_ok"] and not react["trajectory_ok"] and not react["passed"]
        assert report["metrics"]["trajectory_accuracy"] == 0.8


class TestRegression:
    def test_planted_regression_is_caught(self):
        baseline = evaluate(agent(), GOLDEN, fair_judge())
        candidate = evaluate(agent(skip_search_for=["Python"]), GOLDEN, fair_judge())
        verdict = compare(baseline, candidate, tolerance=0.05)
        assert verdict["regressed"] and verdict["newly_failing"] == ["python-release"]
        assert abs(verdict["pass_rate_delta"] + 0.2) < 1e-9

    def test_crash_in_one_case_is_a_regression_not_a_crash(self):
        baseline = evaluate(agent(), GOLDEN, fair_judge())
        candidate = evaluate(agent(crash_on=["6 * 7"]), GOLDEN, fair_judge())
        assert compare(baseline, candidate)["newly_failing"] == ["arithmetic"]

    def test_within_tolerance_is_not_a_regression(self):
        baseline = evaluate(agent(), GOLDEN, fair_judge())
        same = evaluate(agent(), GOLDEN, fair_judge())
        assert compare(baseline, same) == {"pass_rate_delta": 0.0, "regressed": False, "newly_failing": []}
        slightly_worse = evaluate(agent(skip_search_for=["Python"]), GOLDEN, fair_judge())
        assert not compare(baseline, slightly_worse, tolerance=0.25)["regressed"]
