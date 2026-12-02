from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage

from exercise import build_graph, redact, respond, trim


def test_redact_replaces_by_id():
    h = HumanMessage("my PASSWORD is hunter2", id="h1")
    out = redact({"messages": [h, AIMessage("ok", id="a1")]})["messages"]
    assert len(out) == 1 and out[0].id == "h1" and out[0].content == "[redacted]"
    assert redact({"messages": [HumanMessage("hi", id="h2")]}) == {"messages": []}


def test_respond_uses_last_human_message():
    msgs = [HumanMessage("one", id="1"), AIMessage("x", id="2"), HumanMessage("two", id="3"), AIMessage("y", id="4")]
    (reply,) = respond({"messages": msgs})["messages"]
    assert isinstance(reply, AIMessage) and reply.content == "You said: two"


def test_trim_removes_oldest():
    msgs = [HumanMessage(str(i), id=str(i)) for i in range(6)]
    out = trim({"messages": msgs})["messages"]
    assert all(isinstance(m, RemoveMessage) for m in out)
    assert [m.id for m in out] == ["0", "1"]
    assert trim({"messages": msgs[:3]}) == {"messages": []}


def test_graph_redacts_in_place_and_answers():
    out = build_graph().invoke({"messages": [("user", "the password is 42")]})
    human, ai = out["messages"]
    assert human.content == "[redacted]" and human.id
    assert ai.content == "You said: [redacted]"


def test_graph_trims_long_history():
    history = [("user", "a"), ("ai", "b"), ("user", "c"), ("ai", "d"), ("user", "e")]
    out = build_graph().invoke({"messages": history})
    assert [m.content for m in out["messages"]] == ["c", "d", "e", "You said: e"]
