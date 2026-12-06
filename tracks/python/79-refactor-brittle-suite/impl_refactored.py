"""Checkout pricing, refactored: same behaviour as impl.py, different internals.

(A teammate's refactor: coupons became a table, the private helpers are gone, and the tax rate is
fetched before anything else. Every promise in impl.py's docstring still holds.)
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Callable, Protocol


class TaxRates(Protocol):
    def rate_for(self, region: str) -> Decimal: ...


@dataclass(frozen=True)
class Item:
    sku: str
    unit_cents: int
    qty: int = 1


@dataclass(frozen=True)
class Receipt:
    subtotal: int
    discount: int
    tax: int
    total: int


COUPONS: dict[str, Callable[[int], int]] = {
    "SAVE10": lambda subtotal: subtotal // 10,
    "FLAT500": lambda subtotal: min(500, subtotal),
}


def _round_cents(amount: Decimal) -> int:
    return int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP))


class Checkout:
    def __init__(self, tax_rates: TaxRates):
        self.rates = tax_rates

    def price(self, items: list[Item], *, region: str, coupon: str | None = None) -> Receipt:
        rate = self.rates.rate_for(region)
        if any(item.qty < 1 for item in items):
            raise ValueError("bad quantity")
        subtotal = sum(item.unit_cents * item.qty for item in items)
        if coupon is not None and coupon.upper() not in COUPONS:
            raise ValueError("unknown coupon")
        discount = COUPONS[coupon.upper()](subtotal) if coupon else 0
        tax = _round_cents((subtotal - discount) * rate)
        return Receipt(subtotal, discount, tax, subtotal - discount + tax)
