from datetime import UTC, datetime, timedelta
from decimal import Decimal
from itertools import count
from typing import Protocol

import pytest

from domain import InvalidTransition, Money, OrderStatus
from exercise import (EventBus, InMemoryOrderRepository, OrderNotFound, OrderPaid, OrderPlaced,
                      OrderRepository, OrderService, PaymentDeclined, PaymentFailed, PaymentGateway,
                      Receipt)
from pricing import Discount, PricingEngine, Quote, percent_off

T0 = datetime(2026, 3, 5, 12, 0, tzinfo=UTC)


def eur(text: str) -> Money:
    return Money(Decimal(text))


class FakeGateway:
    """Records charges; declines with `decline_reason` when it is set."""

    def __init__(self) -> None:
        self.charges: list[tuple[str, Money, str]] = []
        self.decline_reason: str | None = None

    def charge(self, customer_id: str, amount: Money, idempotency_key: str) -> str:
        if self.decline_reason:
            raise PaymentDeclined(self.decline_reason)
        self.charges.append((customer_id, amount, idempotency_key))
        return f"pay-{len(self.charges)}"


class FakeClock:
    def __init__(self) -> None:
        self.now = T0

    def __call__(self) -> datetime:
        self.now += timedelta(minutes=1)
        return self.now


@pytest.fixture
def world():
    """Everything the service needs, all fakes, plus a log of every published event."""
    repo, gateway, bus, events = InMemoryOrderRepository(), FakeGateway(), EventBus(), []
    for kind in (OrderPlaced, OrderPaid, PaymentFailed):
        bus.subscribe(kind, events.append)
    ids = count(1)
    svc = OrderService(repo, gateway, PricingEngine([percent_off(10)]), bus,
                       clock=FakeClock(), new_id=lambda: f"o{next(ids)}")
    return svc, repo, gateway, bus, events


BASKET = [("book", eur("12.50"), 2), ("pen", eur("1.20"), 10)]  # 37.00, 10% off -> 33.30


# ---- the pieces ----

def test_ports_are_protocols():
    assert Protocol in OrderRepository.__mro__ and Protocol in PaymentGateway.__mro__


def test_event_bus_dispatches_by_event_type():
    bus, got = EventBus(), []
    bus.subscribe(OrderPaid, lambda e: got.append(("first", e.order_id)))
    bus.subscribe(OrderPaid, lambda e: got.append(("second", e.order_id)))
    bus.subscribe(PaymentFailed, lambda e: got.append(("failed", e.order_id)))
    bus.publish(OrderPaid("o1", "p1", eur("1"), T0))
    bus.publish(OrderPlaced("o2", "c1", eur("1"), T0))  # nobody listens: fine
    assert got == [("first", "o1"), ("second", "o1")]


def test_repository_stores_copies():
    from domain import Order
    repo = InMemoryOrderRepository()
    o = Order("o1", "c1")
    repo.save(o)
    o.add_line("a", eur("1"))  # not saved yet
    assert repo.get("o1").lines == ()
    repo.save(o)
    assert len(repo.get("o1").lines) == 1
    with pytest.raises(OrderNotFound):
        repo.get("nope")


# ---- place_order ----

def test_place_order(world):
    svc, repo, _, _, events = world
    order = svc.place_order("c1", BASKET)
    assert order.id == "o1" and order.status is OrderStatus.PENDING and order.subtotal == eur("37.00")
    assert repo.get("o1").subtotal == eur("37.00")
    assert events == [OrderPlaced("o1", "c1", eur("33.30"), T0 + timedelta(minutes=1))]


def test_place_order_rejects_bad_input_and_saves_nothing(world):
    svc, repo, _, _, events = world
    with pytest.raises(ValueError):
        svc.place_order("c1", [])
    with pytest.raises(ValueError):
        svc.place_order("c1", [("book", eur("12.50"), 0)])
    with pytest.raises(OrderNotFound):
        repo.get("o1")
    assert events == []


# ---- checkout ----

def test_checkout_charges_marks_paid_and_publishes(world):
    svc, repo, gateway, _, events = world
    svc.place_order("c1", BASKET)
    receipt = svc.checkout("o1")
    quote = Quote(eur("37.00"), (Discount("10% off", eur("3.70")),))
    assert receipt == Receipt("o1", "pay-1", quote, T0 + timedelta(minutes=2))
    assert gateway.charges == [("c1", eur("33.30"), "o1")]  # idempotency key = order id
    assert repo.get("o1").status is OrderStatus.PAID  # the change was saved
    assert events[-1] == OrderPaid("o1", "pay-1", eur("33.30"), receipt.paid_at)


def test_subscribers_see_the_saved_state(world):
    svc, repo, _, bus, _ = world
    seen = []
    bus.subscribe(OrderPaid, lambda e: seen.append(repo.get(e.order_id).status))
    svc.place_order("c1", BASKET)
    svc.checkout("o1")
    assert seen == [OrderStatus.PAID]


def test_declined_payment_leaves_order_pending(world):
    svc, repo, gateway, _, events = world
    svc.place_order("c1", BASKET)
    gateway.decline_reason = "card expired"
    with pytest.raises(PaymentDeclined):
        svc.checkout("o1")
    assert repo.get("o1").status is OrderStatus.PENDING
    assert events[-1] == PaymentFailed("o1", "card expired", T0 + timedelta(minutes=2))
    assert not any(isinstance(e, OrderPaid) for e in events)
    gateway.decline_reason = None  # customer fixes their card and retries
    assert svc.checkout("o1").payment_id == "pay-1"


def test_never_charges_twice(world):
    svc, _, gateway, _, events = world
    svc.place_order("c1", BASKET)
    svc.checkout("o1")
    with pytest.raises(InvalidTransition):
        svc.checkout("o1")
    assert len(gateway.charges) == 1
    assert sum(isinstance(e, OrderPaid) for e in events) == 1


def test_unknown_and_cancelled_orders(world):
    svc, repo, gateway, _, _ = world
    with pytest.raises(OrderNotFound):
        svc.checkout("missing")
    svc.place_order("c1", BASKET)
    assert svc.cancel("o1").status is OrderStatus.CANCELLED
    assert repo.get("o1").status is OrderStatus.CANCELLED
    with pytest.raises(InvalidTransition):
        svc.checkout("o1")
    assert gateway.charges == []


def test_default_clock_and_ids():
    svc = OrderService(InMemoryOrderRepository(), FakeGateway(), PricingEngine(), EventBus())
    a = svc.place_order("c1", BASKET)
    b = svc.place_order("c1", BASKET)
    assert a.id != b.id
    assert svc.checkout(a.id).paid_at.tzinfo is not None  # aware datetimes, never naive
