from langchain_core.messages import AIMessage

from exercise import build_graph, make_executor, route
from fakes import ScriptedChatModel


def plan_call(steps):
    return AIMessage("", tool_calls=[{"name": "Plan", "args": {"steps": steps}, "id": "p1", "type": "tool_call"}])


def test_executor_runs_the_next_step_with_context():
    model = ScriptedChatModel(responses=["it is a graph library"])
    state = {"question": "What is LangGraph?", "plan": ["define it", "who uses it"],
             "past_steps": [("define it", "a library")]}
    out = make_executor(model)(state)
    assert out == {"past_steps": [("who uses it", "it is a graph library")]}
    prompt = model.calls[0][-1].content
    assert "What is LangGraph?" in prompt and "who uses it" in prompt and "a library" in prompt


def test_route():
    assert route({"plan": ["a", "b"], "past_steps": [("a", "x")]}) == "executor"
    assert route({"plan": ["a", "b"], "past_steps": [("a", "x"), ("b", "y")]}) == "synthesize"


def test_plan_execute_synthesize():
    model = ScriptedChatModel(responses=[
        plan_call(["define LangGraph", "find its main features"]),
        "LangGraph is a graph runtime for LLM apps.",
        "Features: state, checkpoints, interrupts.",
        "LangGraph is a graph runtime with state, checkpoints and interrupts.",
    ])
    out = build_graph(model).invoke({"question": "What is LangGraph?"})
    assert out["plan"] == ["define LangGraph", "find its main features"]
    assert [s for s, _ in out["past_steps"]] == out["plan"]
    assert out["past_steps"][1][1] == "Features: state, checkpoints, interrupts."
    assert out["answer"].startswith("LangGraph is a graph runtime with")
    assert len(model.calls) == 4
    synth_prompt = model.calls[3][-1].content
    assert "graph runtime for LLM apps" in synth_prompt and "checkpoints, interrupts" in synth_prompt
