from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END

from exercise import build_agent, make_tool_node, route
from fakes import ScriptedChatModel
from tools import TOOLS


def call(name, args, id):
    return {"name": name, "args": args, "id": id, "type": "tool_call"}


def test_runs_each_call_in_order():
    node = make_tool_node(TOOLS)
    ai = AIMessage("", tool_calls=[call("calculator", {"expression": "1+1"}, "x"),
                                   call("search", {"query": "react"}, "y")])
    out = node({"messages": [HumanMessage("q"), ai]})["messages"]
    assert [m.tool_call_id for m in out] == ["x", "y"]
    assert [m.name for m in out] == ["calculator", "search"]
    assert out[0].content == "2" and "ReAct" in out[1].content
    assert all(isinstance(m, ToolMessage) and m.status == "success" for m in out)


def test_errors_become_observations():
    node = make_tool_node(TOOLS)
    ai = AIMessage("", tool_calls=[call("calculator", {"expression": "__import__('os')"}, "bad"),
                                   call("fly", {}, "nope")])
    bad, nope = node({"messages": [ai]})["messages"]
    assert bad.status == "error" and bad.content.startswith("Error:") and bad.tool_call_id == "bad"
    assert nope.status == "error" and nope.content == "Error: unknown tool fly" and nope.tool_call_id == "nope"


def test_route():
    assert route({"messages": [AIMessage("", tool_calls=[call("search", {"query": "q"}, "1")])]}) == "tools"
    assert route({"messages": [AIMessage("done")]}) == END
    assert route({"messages": [HumanMessage("hi")]}) == END


def test_agent_recovers_from_tool_error():
    model = ScriptedChatModel(responses=[
        AIMessage("", tool_calls=[call("calculator", {"expression": "two plus two"}, "c1")]),
        AIMessage("", tool_calls=[call("calculator", {"expression": "2+2"}, "c2")]),
        "4",
    ])
    out = build_agent(model).invoke({"messages": [("user", "two plus two?")]})
    tool_msgs = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert [m.status for m in tool_msgs] == ["error", "success"]
    assert out["messages"][-1].content == "4" and len(model.calls) == 3
