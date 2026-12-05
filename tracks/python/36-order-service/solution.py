"""Order pipeline, part 3: a service layer that wires domain, pricing, storage, payments and events."""

from collections import defaultdict
from collections.abc import Callable, Iterable
from copy import deepcopy
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import uuid4

from domain import InvalidTransition, Money, Order, OrderError, OrderStatus
from pricing import PricingEngine, Quote


# ---- errors ----

class OrderNotFound(OrderError):
    pass


class PaymentDeclined(Exception):
    pass


# ---- domain events: facts, named in the past tense ----

@dataclass(frozen=True)
class OrderPlaced:
    order_id: str
    customer_id: str
    total: Money
    at: datetime


@dataclass(frozen=True)
class OrderPaid:
    order_id: str
    payment_id: str
    amount: Money
    at: datetime


@dataclass(frozen=True)
class PaymentFailed:
    order_id: str
    reason: str
    at: datetime


class EventBus:
    def __init__(self) -> None:
        self._handlers: defaultdict[type, list[Callable[[Any], None]]] = defaultdict(list)

    def subscribe[E](self, event_type: type[E], handler: Callable[[E], None]) -> None:
        self._handlers[event_type].append(handler)

    def publish(self, event: object) -> None:
        for handler in list(self._handlers[type(event)]):
            handler(event)


# ---- ports ----

class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...
    def get(self, order_id: str) -> Order: ...


class PaymentGateway(Protocol):
    def charge(self, customer_id: str, amount: Money, idempotency_key: str) -> str: ...


class InMemoryOrderRepository:
    """Stores copies, like a real database would: changes count only once saved."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.id] = deepcopy(order)

    def get(self, order_id: str) -> Order:
        try:
            return deepcopy(self._orders[order_id])
        except KeyError:
            raise OrderNotFound(order_id) from None


# ---- the service ----

@dataclass(frozen=True)
class Receipt:
    order_id: str
    payment_id: str
    quote: Quote
    paid_at: datetime


class OrderService:
    def __init__(self, repo: OrderRepository, payments: PaymentGateway, pricing: PricingEngine,
                 bus: EventBus, clock: Callable[[], datetime] = lambda: datetime.now(UTC),
                 new_id: Callable[[], str] = lambda: uuid4().hex) -> None:
        self.repo = repo
        self.payments = payments
        self.pricing = pricing
        self.bus = bus
        self.clock = clock
        self.new_id = new_id

    def place_order(self, customer_id: str, lines: Iterable[tuple[str, Money, int]]) -> Order:
        order = Order(self.new_id(), customer_id)
        for sku, price, quantity in lines:
            order.add_line(sku, price, quantity)
        if not order.lines:
            raise ValueError("an order needs at least one line")
        self.repo.save(order)
        total = self.pricing.quote(order).total
        self.bus.publish(OrderPlaced(order.id, customer_id, total, self.clock()))
        return order

    def checkout(self, order_id: str) -> Receipt:
        order = self.repo.get(order_id)
        # Check before the side effect: never charge for an order we can't mark paid.
        if order.status is not OrderStatus.PENDING:
            raise InvalidTransition(f"order {order_id} is {order.status.value}")
        quote = self.pricing.quote(order)
        try:
            payment_id = self.payments.charge(order.customer_id, quote.total, idempotency_key=order.id)
        except PaymentDeclined as err:
            self.bus.publish(PaymentFailed(order.id, str(err), self.clock()))
            raise
        order.mark_paid()
        self.repo.save(order)
        receipt = Receipt(order.id, payment_id, quote, self.clock())
        self.bus.publish(OrderPaid(order.id, payment_id, quote.total, receipt.paid_at))
        return receipt

    def cancel(self, order_id: str) -> Order:
        order = self.repo.get(order_id)
        order.cancel()
        self.repo.save(order)
        return order
