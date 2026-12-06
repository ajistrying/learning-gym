import pytest
from langchain_core.messages import HumanMessage, SystemMessage

from exercise import (ANSWER_PROMPT, ESCALATION_REPLY, FAQ, PASSWORD_RESET_REPLY, build_graph, retrieve,
                      route_ticket)
from fakes import ScriptedChatModel


def no_llm():
    return ScriptedChatModel(responses=[])  # raises if anyone calls it


@pytest.mark.parametrize("text, route", [
    ("I forgot my password", "password_reset"),
    ("Where is my order A200?", "order_status"),
    ("How long does express shipping take?", "answer"),
    ("Can I pay with bitcoin?", "escalate"),
    ("Refund order A100 or I call my lawyer", "escalate"),
    ("Someone used my card, this is fraud. Reset my password!", "escalate"),
    ("Password reset for order A100 please", "password_reset"),
])
def test_routing_rules_and_precedence(text, route):
    assert route_ticket(text) == route


def test_retrieve_returns_matching_policy_snippets():
    assert retrieve("How do returns work?") == [FAQ["returns"]]
    assert retrieve("Was my card charged before shipping?") == [FAQ["shipping"], FAQ["billing"]]
    assert retrieve("hello") == []


def test_deterministic_routes_make_zero_llm_calls():
    graph = build_graph(no_llm())
    assert graph.invoke({"text": "I forgot my password"}) == {
        "text": "I forgot my password", "route": "password_reset", "reply": PASSWORD_RESET_REPLY}
    assert graph.invoke({"text": "Where is A200?"})["reply"] == "Order A200 is processing."
    unknown = graph.invoke({"text": "Status of Z999?"})["reply"]
    assert "Z999" in unknown and "couldn't find" in unknown
    assert graph.invoke({"text": "My lawyer will hear about this"})["reply"] == ESCALATION_REPLY


def test_ungrounded_question_escalates_instead_of_guessing():
    out = build_graph(no_llm()).invoke({"text": "Do you have a physical store in Japan?"})
    assert out["route"] == "escalate" and out["reply"] == ESCALATION_REPLY


def test_answer_is_one_grounded_llm_call():
    model = ScriptedChatModel(responses=["Express shipping takes 1-2 business days."])
    out = build_graph(model).invoke({"text": "How long does express shipping take?"})
    assert out["route"] == "answer" and out["reply"] == "Express shipping takes 1-2 business days."
    assert len(model.calls) == 1
    system, human = model.calls[0]
    assert isinstance(system, SystemMessage) and system.content == ANSWER_PROMPT
    assert isinstance(human, HumanMessage)
    assert FAQ["shipping"] in human.content, "the call is augmented with the matching policy"
    assert "How long does express shipping take?" in human.content
    assert FAQ["billing"] not in human.content, "only relevant policy goes in the prompt"
    assert model.bound_tools == [], "a workflow step does not need tools"


def test_llm_call_budget_over_a_ticket_batch():
    model = ScriptedChatModel(respond=lambda msgs: "Here is what our policy says.")
    graph = build_graph(model)
    tickets = [
        "I forgot my password",
        "Where is order A100?",
        "Where is order A300?",
        "Can I return shoes I wore once?",
        "This is fraud, I want a chargeback",
        "What's the weather like?",
        "When is my card charged?",
    ]
    routes = [graph.invoke({"text": t})["route"] for t in tickets]
    assert routes == ["password_reset", "order_status", "order_status", "answer", "escalate", "escalate", "answer"]
    assert len(model.calls) == 2, "7 tickets, 2 LLM calls: the model runs only where judgement is needed"
