import re
from typing import Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

ORDERS = {"A100": "shipped", "A200": "processing", "A300": "delivered"}
FAQ = {
    "shipping": "Standard shipping takes 3-5 business days; express takes 1-2 business days.",
    "returns": "Unused items can be returned within 30 days in their original packaging for a full refund.",
    "billing": "Cards are charged when the order ships. Invoices are under Account > Billing.",
}
FAQ_KEYWORDS = {
    "shipping": ("shipping", "ship", "express"),
    "returns": ("return", "refund"),
    "billing": ("invoice", "charge", "billing", "card"),
}
ESCALATION_TERMS = ("lawyer", "legal", "chargeback", "fraud", "close my account")
ORDER_ID = re.compile(r"\b[A-Z]\d{3}\b")

PASSWORD_RESET_REPLY = "You can reset your password at example.com/reset. The link expires in 1 hour."
ESCALATION_REPLY = "I've passed this to a member of our team. They will reply within one business day."
ANSWER_PROMPT = "You answer customer support tickets. Use only the policy text provided. Be brief and friendly."

Route = Literal["escalate", "password_reset", "order_status", "answer"]


class Ticket(TypedDict, total=False):
    text: str
    route: Route
    reply: str


def retrieve(text: str) -> list[str]:
    lower = text.lower()
    return [FAQ[topic] for topic, words in FAQ_KEYWORDS.items() if any(w in lower for w in words)]


def route_ticket(text: str) -> Route:
    lower = text.lower()
    if any(term in lower for term in ESCALATION_TERMS):
        return "escalate"
    if "password" in lower:
        return "password_reset"
    if ORDER_ID.search(text):
        return "order_status"
    return "answer" if retrieve(text) else "escalate"  # no grounding -> a human, not a guess


def build_graph(model):
    def triage(state: Ticket) -> dict:
        return {"route": route_ticket(state["text"])}

    def escalate(state: Ticket) -> dict:
        return {"reply": ESCALATION_REPLY}

    def password_reset(state: Ticket) -> dict:
        return {"reply": PASSWORD_RESET_REPLY}

    def order_status(state: Ticket) -> dict:
        order_id = ORDER_ID.search(state["text"]).group()
        if order_id not in ORDERS:
            return {"reply": f"I couldn't find order {order_id}. Please check the number on your confirmation email."}
        return {"reply": f"Order {order_id} is {ORDERS[order_id]}."}

    def answer(state: Ticket) -> dict:
        policy = "\n".join(retrieve(state["text"]))
        reply = model.invoke([SystemMessage(ANSWER_PROMPT),
                              HumanMessage(f"Policy:\n{policy}\n\nTicket:\n{state['text']}")])
        return {"reply": reply.text}

    builder = StateGraph(Ticket)
    builder.add_node("triage", triage)
    for node in (escalate, password_reset, order_status, answer):
        builder.add_node(node.__name__, node)
        builder.add_edge(node.__name__, END)
    builder.add_edge(START, "triage")
    builder.add_conditional_edges("triage", lambda s: s["route"])
    return builder.compile()
