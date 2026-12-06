from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class Order(TypedDict, total=False):
    order_id: str
    amount: int
    notified: bool
    approved: bool
    charge_id: str


def build_graph(payments, notifier, checkpointer):
    def notify_approver(state: Order) -> dict:
        notifier.send("approver", f"Approve order {state['order_id']} for ${state['amount']}?")
        return {"notified": True}

    def request_approval(state: Order) -> Command[Literal["charge", "__end__"]]:
        approved = bool(interrupt({"order_id": state["order_id"], "amount": state["amount"]}))
        return Command(update={"approved": approved}, goto="charge" if approved else END)

    def charge(state: Order) -> dict:
        key = f"order:{state['order_id']}"  # derived from durable state: identical on every re-run
        return {"charge_id": payments.charge(state["amount"], idempotency_key=key)}

    builder = StateGraph(Order)
    builder.add_node("notify_approver", notify_approver)
    builder.add_node("request_approval", request_approval)
    builder.add_node("charge", charge)
    builder.add_edge(START, "notify_approver")
    builder.add_edge("notify_approver", "request_approval")
    builder.add_edge("charge", END)
    return builder.compile(checkpointer=checkpointer)


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


# money moves in this graph: every checkpoint must be on disk before the next step starts
DURABILITY = "sync"


def start(graph, thread_id: str, order_id: str, amount: int) -> dict:
    out = graph.invoke({"order_id": order_id, "amount": amount}, _config(thread_id), durability=DURABILITY)
    return out["__interrupt__"][0].value


def decide(graph, thread_id: str, approved: bool) -> dict:
    return graph.invoke(Command(resume=approved), _config(thread_id), durability=DURABILITY)


def recover(graph, thread_id: str) -> dict:
    return graph.invoke(None, _config(thread_id), durability=DURABILITY)
