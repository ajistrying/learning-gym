"""Order pipeline, part 2: a pricing engine built from small, composable rules.

domain.py is the reference solution of part 1 (Money, LineItem, Order, ...). Build on it.
"""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from decimal import Decimal

from domain import Money, Order


# The old way, for contrast. Every new promotion means editing this function again.
def legacy_discount(order: Order, promo: str) -> Money:
    if promo == "summer":
        return order.subtotal * Decimal("0.10")
    elif promo == "pens":
        line = order.line_for("PEN")
        if line and line.quantity >= 10:
            return line.total * Decimal("0.20")
    elif promo == "welcome":
        if order.subtotal >= Money("20"):
            return Money("5")
    return Money.zero(order.currency)


# TODO: Discount, PricingRule, percent_off, bulk_discount, buy_n_get_one_free, coupon, best_of,
#       Quote, PricingEngine (see lesson.md)
