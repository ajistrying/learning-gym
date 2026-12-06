import pytest
from langgraph.checkpoint.memory import InMemorySaver

from exercise import build_graph, decide, recover, start
from services import FakeNotifier, FakePayments, ProcessCrash

CFG = {"configurable": {"thread_id": "t"}}


def test_pause_and_resume_notify_once_and_charge_once():
    payments, notifier = FakePayments(), FakeNotifier()
    graph = build_graph(payments, notifier, InMemorySaver())
    assert start(graph, "t", "A1", 40) == {"order_id": "A1", "amount": 40}
    assert notifier.sent == [("approver", "Approve order A1 for $40?")]
    final = decide(graph, "t", True)
    assert notifier.sent == [("approver", "Approve order A1 for $40?")], \
        "resuming re-runs the interrupted node from its first line: the approver got a second email"
    assert payments.charges == {"order:A1": ("ch_1", 40)}
    assert final["charge_id"] == "ch_1" and final["approved"] is True


def test_rejection_charges_nothing():
    payments = FakePayments()
    graph = build_graph(payments, FakeNotifier(), InMemorySaver())
    start(graph, "t", "B2", 99)
    final = decide(graph, "t", False)
    assert final["approved"] is False and "charge_id" not in final
    assert payments.requests == 0


def test_crash_after_charging_recovers_without_double_charge():
    saver = InMemorySaver()  # stands in for Postgres: it outlives the worker
    payments = FakePayments(crash_after_charge=True)
    graph = build_graph(payments, FakeNotifier(), saver)
    start(graph, "t", "C3", 25)
    with pytest.raises(ProcessCrash):
        decide(graph, "t", True)

    # a fresh worker: new graph object and new notifier, same checkpointer, same payment provider
    notifier = FakeNotifier()
    graph = build_graph(payments, notifier, saver)
    assert graph.get_state(CFG).next == ("charge",), "only the charge step should be left to do"
    final = recover(graph, "t")
    assert "__interrupt__" not in final, "the approval was already saved; don't ask again"
    assert notifier.sent == [], "don't re-notify the approver"
    assert payments.requests == 2, "the charge step ran again"
    assert payments.charges == {"order:C3": ("ch_1", 25)}, "but the card was charged only once"
    assert final["charge_id"] == "ch_1"


def test_approval_is_durable_before_money_moves():
    seen = []
    payments = FakePayments()
    graph = build_graph(payments, FakeNotifier(), InMemorySaver())
    payments.on_charge = lambda: seen.append(graph.get_state(CFG).next)
    start(graph, "t", "D4", 10)
    decide(graph, "t", True)
    # what a crash at this exact moment would recover from
    assert seen == [("charge",)], "the approval must be checkpointed before the charge starts (durability)"
