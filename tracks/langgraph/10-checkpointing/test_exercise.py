import pytest
from langgraph.checkpoint.memory import InMemorySaver

from exercise import build_chatbot, chat, fork, transcript
from fakes import ScriptedChatModel


def echo_model():
    # replies with the latest user text in upper case, and how many messages it was shown
    return ScriptedChatModel(respond=lambda msgs: f"{msgs[-1].content.upper()} ({len(msgs) - 1})")


def test_memory_per_thread():
    graph = build_chatbot(echo_model(), InMemorySaver())
    assert chat(graph, "t1", "hi") == "HI (1)"
    assert chat(graph, "t1", "again") == "AGAIN (3)", "second turn must see the first turn's history"
    assert chat(graph, "t2", "fresh") == "FRESH (1)", "threads are independent"
    assert transcript(graph, "t1") == ["hi", "HI (1)", "again", "AGAIN (3)"]
    assert transcript(graph, "nobody") == []


def test_fork_from_an_earlier_checkpoint():
    graph = build_chatbot(echo_model(), InMemorySaver())
    chat(graph, "t", "a")
    chat(graph, "t", "b")
    assert fork(graph, "t", 2, "c") == "C (3)"
    assert transcript(graph, "t") == ["a", "A (1)", "c", "C (3)"], "the fork is the new latest state"
    lengths = [len(s.values.get("messages", [])) for s in graph.get_state_history({"configurable": {"thread_id": "t"}})]
    assert lengths.count(4) >= 2, "the old branch is still in the history"


def test_fork_needs_an_existing_checkpoint():
    graph = build_chatbot(echo_model(), InMemorySaver())
    chat(graph, "t", "a")
    with pytest.raises(ValueError):
        fork(graph, "t", 7, "x")
