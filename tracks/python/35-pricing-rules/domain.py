"""Order pipeline, part 1 (reference): the domain model. No I/O, only rules."""

from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import Enum
from functools import total_ordering

CENT = Decimal("0.01")


class OrderError(Exception):
    """A business rule about orders was broken."""


class InvalidTransition(OrderError):
    """The order's status does not allow this step."""


class CurrencyMismatch(ValueError):
    """Two amounts in different currencies were combined."""


@total_ordering
@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "EUR"

    def __post_init__(self) -> None:
        if isinstance(self.amount, float):
            raise TypeError("money must not be a float: pass a Decimal, int or str")
        try:
            amount = Decimal(self.amount)
        except InvalidOperation:
            raise ValueError(f"not an amount: {self.amount!r}") from None
        if not amount.is_finite():
            raise ValueError(f"amount must be finite: {self.amount!r}")
        if not (len(self.currency) == 3 and self.currency.isalpha() and self.currency.isupper()):
            raise ValueError(f"currency must be a 3-letter code like 'EUR': {self.currency!r}")
        object.__setattr__(self, "amount", amount.quantize(CENT, rounding=ROUND_HALF_UP))

    @classmethod
    def zero(cls, currency: str = "EUR") -> "Money":
        return cls(Decimal(0), currency)

    def _same_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise CurrencyMismatch(f"{self.currency} vs {other.currency}")

    def __add__(self, other: object) -> "Money":
        if not isinstance(other, Money):
            return NotImplemented
        self._same_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: object) -> "Money":
        if not isinstance(other, Money):
            return NotImplemented
        self._same_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, factor: object) -> "Money":
        if isinstance(factor, bool) or not isinstance(factor, int | Decimal):
            return NotImplemented
        return Money(self.amount * factor, self.currency)

    __rmul__ = __mul__

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._same_currency(other)
        return self.amount < other.amount

    def __str__(self) -> str:
        return f"{self.amount} {self.currency}"


@dataclass(frozen=True)
class LineItem:
    sku: str
    unit_price: Money
    quantity: int = 1

    def __post_init__(self) -> None:
        sku = self.sku.strip().upper()
        if not sku:
            raise ValueError("sku must not be blank")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int) or self.quantity < 1:
            raise ValueError(f"quantity must be a positive int, got {self.quantity!r}")
        if self.unit_price <= Money.zero(self.unit_price.currency):
            raise ValueError(f"unit price must be positive, got {self.unit_price}")
        object.__setattr__(self, "sku", sku)

    @property
    def total(self) -> Money:
        return self.unit_price * self.quantity


class OrderStatus(Enum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


ALLOWED: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.SHIPPED},
    OrderStatus.SHIPPED: set(),
    OrderStatus.CANCELLED: set(),
}


@dataclass(eq=False)
class Order:
    """An entity: it has an identity (id) and a lifecycle. Equality is by id, not by contents."""

    id: str
    customer_id: str
    currency: str = "EUR"
    lines: tuple[LineItem, ...] = ()
    status: OrderStatus = OrderStatus.PENDING

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.customer_id.strip():
            raise ValueError("order id and customer id must not be blank")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Order) and other.id == self.id

    def __hash__(self) -> int:
        return hash(self.id)

    def add_line(self, sku: str, unit_price: Money, quantity: int = 1) -> None:
        if self.status is not OrderStatus.PENDING:
            raise OrderError(f"order {self.id} is {self.status.value}; only pending orders change")
        if unit_price.currency != self.currency:
            raise CurrencyMismatch(f"order is in {self.currency}, item in {unit_price.currency}")
        item = LineItem(sku, unit_price, quantity)
        existing = self.line_for(item.sku)
        if existing is None:
            self.lines = (*self.lines, item)
            return
        if existing.unit_price != item.unit_price:
            raise ValueError(f"{item.sku} is already in the order at {existing.unit_price}")
        merged = replace(existing, quantity=existing.quantity + item.quantity)
        self.lines = tuple(merged if line is existing else line for line in self.lines)

    def remove_line(self, sku: str) -> None:
        if self.status is not OrderStatus.PENDING:
            raise OrderError(f"order {self.id} is {self.status.value}; only pending orders change")
        existing = self.line_for(sku)
        if existing is None:
            raise KeyError(sku)
        self.lines = tuple(line for line in self.lines if line is not existing)

    def line_for(self, sku: str) -> LineItem | None:
        sku = sku.strip().upper()
        return next((line for line in self.lines if line.sku == sku), None)

    @property
    def subtotal(self) -> Money:
        return sum((line.total for line in self.lines), Money.zero(self.currency))

    def _move(self, to: OrderStatus) -> None:
        if to not in ALLOWED[self.status]:
            raise InvalidTransition(f"order {self.id}: {self.status.value} -> {to.value} not allowed")
        self.status = to

    def mark_paid(self) -> None:
        if not self.lines:
            raise OrderError(f"order {self.id} is empty")
        self._move(OrderStatus.PAID)

    def ship(self) -> None:
        self._move(OrderStatus.SHIPPED)

    def cancel(self) -> None:
        self._move(OrderStatus.CANCELLED)
