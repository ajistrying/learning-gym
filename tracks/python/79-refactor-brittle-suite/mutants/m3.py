"""Checkout pricing. Read-only: you write tests in exercise.py.

Checkout(tax_rates).price(items, *, region, coupon=None) -> Receipt, all money in integer cents:
- subtotal: sum of unit_cents * qty. Any qty < 1 raises ValueError.
- coupon (case-insensitive, None = no coupon; anything else raises ValueError("unknown coupon")):
    "SAVE10"  -> 10% of the subtotal, rounded down to a whole cent;
    "FLAT500" -> 500 cents, but never more than the subtotal.
- tax: (subtotal - discount) * tax_rates.rate_for(region), rounded half up to a whole cent.
- total: subtotal - discount + tax.
An empty cart prices to all zeros.

TaxRates is a port: production code passes an adapter that reads rates from a config service.
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from typing import Protocol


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


class Checkout:
    def __init__(self, tax_rates: TaxRates):
        self._tax_rates = tax_rates

    def price(self, items: list[Item], *, region: str, coupon: str | None = None) -> Receipt:
        subtotal = self._subtotal(items)
        discount = self._discount(subtotal, coupon)
        tax = self._tax(subtotal - discount, region)
        return Receipt(subtotal, discount, tax, subtotal - discount + tax)

    def _subtotal(self, items: list[Item]) -> int:
        for item in items:
            if item.qty < 1:
                raise ValueError(f"bad quantity for {item.sku}")
        return sum(item.unit_cents * item.qty for item in items)

    def _discount(self, subtotal: int, coupon: str | None) -> int:
        if coupon is None:
            return 0
        code = coupon.upper()
        if code == "SAVE10":
            return subtotal // 10
        if code == "FLAT500":
            return min(500, subtotal)
        raise ValueError("unknown coupon")

    def _tax(self, taxable: int, region: str) -> int:
        rate = self._tax_rates.rate_for(region)
        return int((Decimal(taxable) * rate).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
