from langchain_core.messages import AIMessage
from langgraph.types import Send

from exercise import build_graph, fan_out, make_researcher
from fakes import ScriptedChatModel


def responder(msgs):
    system, human = msgs[0].content, msgs[-1].content
    if system.startswith("Split"):
        return AIMessage("", tool_calls=[{"name": "Topics", "id": "t", "type": "tool_call",
                                          "args": {"topics": ["history", "features", "users"]}}])
    if system.startswith("Research"):
        topic = next(t for t in ["history", "features", "users"] if t in human)  # any prompt wording works
        return f"facts about {topic}"
    return "REPORT:\n" + human


def test_fan_out_sends_one_task_per_topic():
    sends = fan_out({"question": "Q", "subtopics": ["a", "b"]})
    assert all(isinstance(s, Send) and s.node == "research" for s in sends)
    assert [s.arg for s in sends] == [{"question": "Q", "topic": "a"}, {"question": "Q", "topic": "b"}]


def test_researcher_gets_private_input():
    model = ScriptedChatModel(responses=["it's old"])
    assert make_researcher(model)({"question": "Q", "topic": "history"}) == {"notes": ["## history\nit's old"]}


def test_map_reduce_end_to_end():
    model = ScriptedChatModel(respond=responder)
    out = build_graph(model).invoke({"question": "Tell me about LangGraph"})
    assert out["subtopics"] == ["history", "features", "users"]
    assert sorted(out["notes"]) == ["## features\nfacts about features", "## history\nfacts about history",
                                    "## users\nfacts about users"]
    assert len(model.calls) == 1 + 3 + 1
    report = out["report"]
    assert report.startswith("REPORT:") and all(f"facts about {t}" in report for t in ["history", "features", "users"])
