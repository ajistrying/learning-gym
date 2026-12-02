from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from exercise import MAX_STEPS, Plan, build_graph, make_planner
from fakes import ScriptedChatModel


def plan_call(steps):
    return AIMessage("", tool_calls=[{"name": "Plan", "args": {"steps": steps}, "id": "p1", "type": "tool_call"}])


def test_plan_schema():
    assert Plan(steps=["a"]).steps == ["a"]
    assert "steps" in Plan.model_json_schema()["properties"]


def test_planner_returns_structured_plan():
    model = ScriptedChatModel(responses=[plan_call(["Find what LangGraph is", "Find who maintains it"])])
    out = build_graph(model).invoke({"question": "What is LangGraph?"})
    assert out["plan"] == ["Find what LangGraph is", "Find who maintains it"]
    assert model.bound_tools == ["Plan"], "use with_structured_output(Plan)"
    system, human = model.calls[0]
    assert isinstance(system, SystemMessage) and isinstance(human, HumanMessage)
    assert human.content == "What is LangGraph?"


def test_planner_cleans_and_caps():
    model = ScriptedChatModel(responses=[plan_call(["  a ", "", "b", "   ", "c", "d", "e", "f"])])
    out = make_planner(model)({"question": "q"})
    assert out == {"plan": ["a", "b", "c", "d"][:MAX_STEPS]}
    model = ScriptedChatModel(responses=[plan_call(["a", "b", "c"])])
    assert make_planner(model, max_steps=2)({"question": "q"}) == {"plan": ["a", "b"]}


def test_planner_falls_back_to_the_question():
    model = ScriptedChatModel(responses=[plan_call(["", "  "])])
    assert make_planner(model)({"question": "Why is the sky blue?"}) == {"plan": ["Why is the sky blue?"]}
