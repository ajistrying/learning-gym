# This PR touches three files. They are concatenated here; each starts with a "# ===== file:" banner.
# (Read-only. The imports between files are written as they appear in the repo.)
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

# ===== file: pricing/quote.py =====

TAX_RATE = Decimal("0.0825")


@dataclass
class Customer:
    id: str
    tier: str  # "retail" | "wholesale"


class DiscountStrategy:
    """Base class for discount strategies. Subclass and register to add a new discount."""

    def applies(self, **context: Any) -> bool:
        raise NotImplementedError

    def discount(self, subtotal: Decimal, **context: Any) -> Decimal:
        raise NotImplementedError


class WholesaleStrategy(DiscountStrategy):
    def applies(self, **context: Any) -> bool:
        return context.get("tier") == "wholesale" and context.get("units", 0) >= 100

    def discount(self, subtotal: Decimal, **context: Any) -> Decimal:
        return subtotal * Decimal("0.15")


class StrategyRegistry:
    _strategies: dict[str, DiscountStrategy] = {}

    @classmethod
    def register(cls, name: str, strategy: DiscountStrategy) -> None:
        cls._strategies[name] = strategy

    @classmethod
    def best_discount(cls, subtotal: Decimal, **context: Any) -> Decimal:
        found = [s.discount(subtotal, **context) for s in cls._strategies.values() if s.applies(**context)]
        return max(found, default=Decimal(0))


StrategyRegistry.register("wholesale", WholesaleStrategy())


def get_customer(db_path: str, customer_id: str) -> Customer:
    conn = sqlite3.connect(db_path)
    row = conn.execute("SELECT id, tier FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if row is None:
        conn.execute("INSERT INTO customers (id, tier) VALUES (?, 'retail')", (customer_id,))
        conn.commit()
        row = (customer_id, "retail")
    return Customer(*row)


def quote(customer_id: str, lines: list[tuple[str, int]], db_path: str = "/srv/shop.db") -> Decimal:
    """Price an order for a customer: subtotal, best discount, then tax."""
    customer = get_customer(db_path, customer_id)
    conn = sqlite3.connect(db_path)
    subtotal_cents = Decimal(0)
    for sku, qty in lines:
        (price,) = conn.execute("SELECT price_cents FROM products WHERE sku = ?", (sku,)).fetchone()
        subtotal_cents += Decimal(price) * qty / 100
    units = sum(qty for _, qty in lines)
    discounted = subtotal_cents - StrategyRegistry.best_discount(subtotal_cents, tier=customer.tier, units=units)
    tax = (discounted * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return discounted + tax


# ===== file: billing/invoice.py =====
# from pricing.quote import TAX_RATE, get_customer


def invoice_total(customer_id: str, lines: list[tuple[str, int, int]], db_path: str = "/srv/shop.db") -> Decimal:
    """Total for an invoice; lines are (sku, qty, unit_price_cents) as captured at order time."""
    customer = get_customer(db_path, customer_id)
    subtotal = sum(Decimal(price) * qty for _, qty, price in lines) / 100
    units = sum(qty for _, qty, _ in lines)
    if customer.tier == "wholesale" and units >= 100:
        subtotal -= subtotal * Decimal("0.15")
    tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"))
    return subtotal + tax


# ===== file: tests/test_quote.py =====
# from pricing.quote import quote


def test_wholesale_discount(shop_db: str) -> None:
    # shop_db fixture: product "bolt" at 50 cents, customer "acme" is wholesale
    assert quote("acme", [("bolt", 200)], db_path=shop_db) == Decimal("92.01")
