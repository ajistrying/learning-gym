from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from exercise import SPECIALISTS, build_graph, make_specialist
from fakes import ScriptedChatModel


def route(next_):
    return AIMessage("", tool_calls=[{"name": "Route", "args": {"next": next_}, "id": "r", "type": "tool_call"}])


def test_specialist_tags_its_reply():
    model = ScriptedChatModel(responses=["What does total() return for an empty order?"])
    out = make_specialist(model, "hint", SPECIALISTS["hint"])({"messages": [HumanMessage("stuck")]})
    (msg,) = out["messages"]
    assert msg.name == "hint" and msg.content.startswith("What does")
    assert isinstance(model.calls[0][0], SystemMessage) and model.calls[0][0].content == SPECIALISTS["hint"]


def test_supervisor_delegates_then_finishes():
    model = ScriptedChatModel(responses=[route("hint"), "Which line raises?", route("FINISH")])
    out = build_graph(model).invoke({"messages": [("user", "My test fails, help")]})
    assert [m.name for m in out["messages"] if isinstance(m, AIMessage)] == ["hint"]
    assert out["messages"][-1].content == "Which line raises?"
    assert model.bound_tools == ["Route"] and len(model.calls) == 3
    assert out["turns"] == 1


def test_supervisor_can_chain_specialists():
    model = ScriptedChatModel(responses=[route("explainer"), "Reducers merge updates.",
                                         route("hint"), "What should join return?", route("FINISH")])
    out = build_graph(model).invoke({"messages": [("user", "What is a reducer and why does my test fail?")]})
    assert [m.name for m in out["messages"] if isinstance(m, AIMessage)] == ["explainer", "hint"]
    assert model.calls[2][-1].content == "Reducers merge updates.", "the supervisor sees the specialist output"


def test_turn_budget():
    model = ScriptedChatModel(respond=lambda msgs: route("reviewer") if "coordinate" in msgs[0].content else "LGTM")
    out = build_graph(model, max_turns=2).invoke({"messages": [("user", "review")]})
    assert [m.name for m in out["messages"] if isinstance(m, AIMessage)] == ["reviewer", "reviewer"]
    assert out["turns"] == 2
