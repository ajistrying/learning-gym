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
    raise NotImplementedError


def route_ticket(text: str) -> Route:
    raise NotImplementedError


def build_graph(model):
    raise NotImplementedError
