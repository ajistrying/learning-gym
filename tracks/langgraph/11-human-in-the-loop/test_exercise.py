from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from exercise import build_agent
from fakes import ScriptedChatModel

CFG = {"configurable": {"thread_id": "t"}}


def proposing(query, final="done"):
    call = {"name": "search", "args": {"query": query}, "id": "c1", "type": "tool_call"}
    return ScriptedChatModel(responses=[AIMessage("", tool_calls=[call], id="ai-1"), final])


def start(model):
    graph = build_agent(model, InMemorySaver())
    out = graph.invoke({"messages": [("user", "research something")]}, CFG)
    return graph, out


def test_pauses_before_running_tools():
    graph, out = start(proposing("langgraph"))
    (intr,) = out["__interrupt__"]
    assert intr.value["tool_calls"][0]["args"] == {"query": "langgraph"}
    assert graph.get_state(CFG).next == ("review",)
    assert not any(isinstance(m, ToolMessage) for m in out["messages"]), "no tool may run before approval"


def test_approve_runs_the_tool():
    graph, _ = start(proposing("langgraph", "LangGraph builds graphs."))
    out = graph.invoke(Command(resume={"action": "approve"}), CFG)
    tool_msg = next(m for m in out["messages"] if isinstance(m, ToolMessage))
    assert "stateful" in tool_msg.content
    assert out["messages"][-1].content == "LangGraph builds graphs."


def test_edit_replaces_the_call_in_place():
    graph, _ = start(proposing("cooking"))
    out = graph.invoke(Command(resume={"action": "edit", "args": {"query": "python"}}), CFG)
    ais = [m for m in out["messages"] if isinstance(m, AIMessage) and m.tool_calls]
    assert len(ais) == 1 and ais[0].id == "ai-1", "replace the AIMessage by id, don't append"
    assert ais[0].tool_calls[0]["args"] == {"query": "python"}
    tool_msg = next(m for m in out["messages"] if isinstance(m, ToolMessage))
    assert "2023" in tool_msg.content


def test_reject_answers_the_call_and_returns_to_agent():
    model = proposing("secret stuff", "Okay, I won't search for that.")
    graph, _ = start(model)
    out = graph.invoke(Command(resume={"action": "reject", "reason": "off topic"}), CFG)
    tool_msg = next(m for m in out["messages"] if isinstance(m, ToolMessage))
    assert tool_msg.content == "Rejected by human: off topic" and tool_msg.tool_call_id == "c1"
    assert tool_msg.status == "error"
    assert out["messages"][-1].content == "Okay, I won't search for that."
    assert isinstance(model.calls[-1][-1], ToolMessage), "the agent must see the rejection"
