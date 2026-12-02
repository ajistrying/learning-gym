from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from exercise import ask, build_chatbot
from fakes import ScriptedChatModel


def test_model_sees_system_prompt_first():
    model = ScriptedChatModel(responses=["Paris."])
    graph = build_chatbot(model, "Answer in one word.")
    out = graph.invoke({"messages": [("user", "Capital of France?")]})
    sent = model.calls[0]
    assert isinstance(sent[0], SystemMessage) and sent[0].content == "Answer in one word."
    assert isinstance(sent[1], HumanMessage) and sent[1].content == "Capital of France?"
    assert [type(m) for m in out["messages"]] == [HumanMessage, AIMessage], "system prompt must not be stored"
    assert out["messages"][-1].content == "Paris."


def test_ask_returns_text_even_for_content_blocks():
    model = ScriptedChatModel(responses=[AIMessage(content=[{"type": "text", "text": "Blocks work."}])])
    assert ask(build_chatbot(model, "sys"), "hi") == "Blocks work."


def test_history_is_passed_through():
    model = ScriptedChatModel(respond=lambda msgs: f"I see {len(msgs) - 1} messages")
    graph = build_chatbot(model, "sys")
    out = graph.invoke({"messages": [("user", "a"), ("ai", "b"), ("user", "c")]})
    assert out["messages"][-1].content == "I see 3 messages"


def test_works_with_any_chat_model():
    model = GenericFakeChatModel(messages=iter(["from a stock fake"]))
    assert ask(build_chatbot(model, "sys"), "hi") == "from a stock fake"
