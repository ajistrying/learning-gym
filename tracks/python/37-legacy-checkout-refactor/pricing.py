"""Order pipeline, part 2 (reference): a pricing engine built from small, composable rules."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from decimal import Decimal

from domain import Money, Order


@dataclass(frozen=True)
class Discount:
    label: str
    amount: Money  # positive = money off


PricingRule = Callable[[Order], Discount | None]


def _check_pct(pct: int | Decimal) -> Decimal:
    if not 0 < pct <= 100:
        raise ValueError(f"percentage must be in (0, 100], got {pct}")
    return Decimal(pct) / 100


def percent_off(pct: int | Decimal, label: str | None = None) -> PricingRule:
    rate = _check_pct(pct)
    text = label or f"{pct}% off"

    def rule(order: Order) -> Discount | None:
        return Discount(text, order.subtotal * rate) if order.lines else None
    return rule


def bulk_discount(sku: str, min_qty: int, pct: int | Decimal) -> PricingRule:
    rate, sku = _check_pct(pct), sku.strip().upper()

    def rule(order: Order) -> Discount | None:
        line = order.line_for(sku)
        if line is None or line.quantity < min_qty:
            return None
        return Discount(f"bulk {sku}", line.total * rate)
    return rule


def buy_n_get_one_free(sku: str, n: int) -> PricingRule:
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    sku = sku.strip().upper()

    def rule(order: Order) -> Discount | None:
        line = order.line_for(sku)
        free = line.quantity // (n + 1) if line else 0
        return Discount(f"buy {n} get 1 free {sku}", line.unit_price * free) if free else None
    return rule


def coupon(code: str, amount: Money, min_subtotal: Money) -> PricingRule:
    def rule(order: Order) -> Discount | None:
        return Discount(code, amount) if order.lines and order.subtotal >= min_subtotal else None
    return rule


def best_of(*rules: PricingRule) -> PricingRule:
    def rule(order: Order) -> Discount | None:
        found = [d for d in (r(order) for r in rules) if d is not None]
        # max keeps the first of equal discounts
        return max(found, key=lambda d: d.amount.amount, default=None)
    return rule


@dataclass(frozen=True)
class Quote:
    subtotal: Money
    discounts: tuple[Discount, ...] = ()

    @property
    def total_discount(self) -> Money:
        given = sum((d.amount for d in self.discounts), Money.zero(self.subtotal.currency))
        return min(given, self.subtotal)

    @property
    def total(self) -> Money:
        return self.subtotal - self.total_discount


class PricingEngine:
    def __init__(self, rules: Iterable[PricingRule] = ()) -> None:
        self.rules = tuple(rules)

    def quote(self, order: Order) -> Quote:
        zero = Money.zero(order.currency)
        found = (rule(order) for rule in self.rules)
        return Quote(order.subtotal, tuple(d for d in found if d is not None and d.amount > zero))
