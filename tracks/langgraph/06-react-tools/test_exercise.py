from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from exercise import build_agent
from fakes import ScriptedChatModel


def call(name, args, id):
    return {"name": name, "args": args, "id": id, "type": "tool_call"}


def test_react_loop_runs_tool_then_answers():
    model = ScriptedChatModel(responses=[
        AIMessage("", tool_calls=[call("search", {"query": "What is LangGraph?"}, "c1")]),
        "LangGraph builds stateful LLM apps as graphs.",
    ])
    out = build_agent(model).invoke({"messages": [("user", "What is LangGraph?")]})
    kinds = [type(m) for m in out["messages"]]
    assert kinds == [HumanMessage, AIMessage, ToolMessage, AIMessage]
    tool_msg = out["messages"][2]
    assert tool_msg.tool_call_id == "c1" and "stateful" in tool_msg.content
    assert model.bound_tools == ["search", "calculator"]
    assert len(model.calls) == 2
    second = model.calls[1]
    assert isinstance(second[0], SystemMessage) and isinstance(second[-1], ToolMessage)


def test_parallel_tool_calls():
    model = ScriptedChatModel(responses=[
        AIMessage("", tool_calls=[call("calculator", {"expression": "6 * 7"}, "a"),
                                  call("search", {"query": "python"}, "b")]),
        "42, and Python 3.12 came out in 2023.",
    ])
    out = build_agent(model).invoke({"messages": [("user", "6*7 and python release?")]})
    results = {m.tool_call_id: m.content for m in out["messages"] if isinstance(m, ToolMessage)}
    assert results["a"] == "42" and "2023" in results["b"]
    assert out["messages"][-1].content.startswith("42")


def test_no_tool_call_ends_immediately():
    model = ScriptedChatModel(responses=["Hello!"])
    out = build_agent(model).invoke({"messages": [("user", "hi")]})
    assert len(out["messages"]) == 2 and len(model.calls) == 1
