import json
from typing import Annotated

from langchain_core.messages import SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import tools_condition
from pydantic import Field, ValidationError

SYSTEM_PROMPT = "You are an order support agent. Use the tools; if a tool returns an error, read its code and adapt."
MAX_PAGE = 20
MAX_NOTE_CHARS = 200
ROLES = {
    "reader": ["search_orders", "get_order"],
    "refunds": ["search_orders", "get_order", "refund_order"],
}


class Backend:
    """A fake order database. Lookups raise ConnectionError while `down` is True."""

    def __init__(self, orders: dict[str, dict]):
        self.orders = orders  # order_id -> {"customer_id", "status", "total_cents", "notes"}
        self.refunds: dict[str, dict] = {}  # idempotency_key -> refund record
        self.down = False

    def order(self, order_id: str) -> dict | None:
        if self.down:
            raise ConnectionError("orders database unreachable")
        return self.orders.get(order_id)

    def orders_for(self, customer_id: str) -> list[tuple[str, dict]]:
        if self.down:
            raise ConnectionError("orders database unreachable")
        return sorted((oid, o) for oid, o in self.orders.items() if o["customer_id"] == customer_id)

    def refunded_cents(self, order_id: str) -> int:
        return sum(r["amount_cents"] for r in self.refunds.values() if r["order_id"] == order_id)


def ok(data) -> str:
    return json.dumps({"ok": True, "data": data})


def err(code: str, message: str, retryable: bool = False) -> str:
    return json.dumps({"ok": False, "error": {"code": code, "message": message, "retryable": retryable}})


def make_tools(backend: Backend) -> list:
    """Return [search_orders, get_order, refund_order] as @tool functions closed over `backend`."""
    raise NotImplementedError


def run_tool_call(tools_by_name: dict, call: dict) -> ToolMessage:
    """Run one tool call and ALWAYS return a ToolMessage holding an ok()/err() envelope."""
    raise NotImplementedError


def build_agent(model, backend: Backend, role: str):
    raise NotImplementedError
