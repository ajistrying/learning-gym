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
    # A first draft. It works on the happy path, but read the lesson: what happens on resume? After a crash?
    def approve_and_charge(state: Order) -> dict:
        notifier.send("approver", f"Approve order {state['order_id']} for ${state['amount']}?")
        approved = bool(interrupt({"order_id": state["order_id"], "amount": state["amount"]}))
        if not approved:
            return {"approved": False}
        import uuid
        charge_id = payments.charge(state["amount"], idempotency_key=str(uuid.uuid4()))
        return {"approved": True, "charge_id": charge_id}

    builder = StateGraph(Order)
    builder.add_node("approve_and_charge", approve_and_charge)
    builder.add_edge(START, "approve_and_charge")
    builder.add_edge("approve_and_charge", END)
    return builder.compile(checkpointer=checkpointer)


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


# Persisting only at exit is the fastest mode. Is it the right one here?
DURABILITY = "exit"


def start(graph, thread_id: str, order_id: str, amount: int) -> dict:
    out = graph.invoke({"order_id": order_id, "amount": amount}, _config(thread_id), durability=DURABILITY)
    return out["__interrupt__"][0].value


def decide(graph, thread_id: str, approved: bool) -> dict:
    return graph.invoke(Command(resume=approved), _config(thread_id), durability=DURABILITY)


def recover(graph, thread_id: str) -> dict:
    return graph.invoke(None, _config(thread_id), durability=DURABILITY)
