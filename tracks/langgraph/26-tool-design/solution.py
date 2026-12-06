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
    @tool
    def search_orders(
        customer_id: Annotated[str, Field(description="Customer id, e.g. 'c1'.")],
        cursor: Annotated[int, Field(ge=0, description="Offset from a previous page's next_cursor; 0 for the first page.")] = 0,
        limit: Annotated[int, Field(ge=1, le=MAX_PAGE, description=f"Page size, 1-{MAX_PAGE}.")] = 5,
    ) -> str:
        """List a customer's orders as short summaries (id, status, total), one page at a time.
        Use get_order for the full details of one order."""
        rows = backend.orders_for(customer_id)
        page = rows[cursor:cursor + limit]
        next_cursor = cursor + limit if cursor + limit < len(rows) else None
        items = [{"order_id": oid, "status": o["status"], "total_cents": o["total_cents"]} for oid, o in page]
        return ok({"items": items, "next_cursor": next_cursor, "total": len(rows)})

    @tool
    def get_order(order_id: Annotated[str, Field(description="Order id, e.g. 'A100'.")]) -> str:
        """Get one order's full details, including how much has already been refunded."""
        order = backend.order(order_id)
        if order is None:
            return err("NOT_FOUND", f"No order {order_id!r}. Use search_orders to find the customer's order ids.")
        notes = order["notes"]
        return ok({"order_id": order_id, "customer_id": order["customer_id"], "status": order["status"],
                   "total_cents": order["total_cents"], "refunded_cents": backend.refunded_cents(order_id),
                   "notes": notes[:MAX_NOTE_CHARS], "notes_truncated": len(notes) > MAX_NOTE_CHARS})

    @tool
    def refund_order(
        order_id: Annotated[str, Field(description="Order id to refund.")],
        amount_cents: Annotated[int, Field(gt=0, description="Amount to refund in cents; at most the unrefunded total.")],
        idempotency_key: Annotated[str, Field(min_length=8, description="Unique key for this refund decision. "
                                              "Retrying with the same key never refunds twice.")],
    ) -> str:
        """Refund part or all of an order. Side effect: moves money. Safe to retry with the same idempotency_key."""
        previous = backend.refunds.get(idempotency_key)
        if previous is not None:
            if (previous["order_id"], previous["amount_cents"]) != (order_id, amount_cents):
                return err("IDEMPOTENCY_CONFLICT", "This idempotency_key was already used for a different refund.")
            return ok(previous)
        order = backend.order(order_id)
        if order is None:
            return err("NOT_FOUND", f"No order {order_id!r}.")
        remaining = order["total_cents"] - backend.refunded_cents(order_id)
        if amount_cents > remaining:
            return err("INVALID_ARGUMENT", f"amount_cents {amount_cents} exceeds the refundable {remaining}.")
        record = {"refund_id": f"R{len(backend.refunds) + 1}", "order_id": order_id, "amount_cents": amount_cents}
        backend.refunds[idempotency_key] = record
        return ok(record)

    return [search_orders, get_order, refund_order]


def run_tool_call(tools_by_name: dict, call: dict) -> ToolMessage:
    tool_ = tools_by_name.get(call["name"])
    if tool_ is None:
        content = err("PERMISSION_DENIED", f"Tool {call['name']!r} is not available to this agent.")
    else:
        try:
            content = tool_.invoke(call["args"])
        except ValidationError as e:
            problems = "; ".join(f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in e.errors())
            content = err("INVALID_ARGUMENT", problems)
        except (ConnectionError, TimeoutError) as e:
            content = err("UNAVAILABLE", f"{e}. Try again shortly.", retryable=True)
    failed = not json.loads(content)["ok"]
    return ToolMessage(content, tool_call_id=call["id"], name=call["name"], status="error" if failed else "success")


def build_agent(model, backend: Backend, role: str):
    tools = [t for t in make_tools(backend) if t.name in ROLES[role]]
    tools_by_name = {t.name: t for t in tools}
    llm = model.bind_tools(tools)

    def agent(state: MessagesState) -> dict:
        return {"messages": [llm.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])]}

    def run_tools(state: MessagesState) -> dict:
        return {"messages": [run_tool_call(tools_by_name, c) for c in state["messages"][-1].tool_calls]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", run_tools)
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile()
