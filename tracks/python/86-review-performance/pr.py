"""'Customers also bought': related products for the product page, plus the nightly feed export."""
from __future__ import annotations

import re
import sqlite3
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    sku: str
    title: str
    price_cents: int


_related_cache: dict[tuple[str, int], list[Product]] = {}


def related_products(conn: sqlite3.Connection, sku: str, limit: int = 10) -> list[Product]:
    """Products most often bought in the same order as `sku`, most frequent first."""
    key = (sku, limit)
    if key in _related_cache:
        return _related_cache[key]

    lines = conn.execute("SELECT order_id, sku FROM order_lines").fetchall()
    orders_with_sku = {order_id for order_id, line_sku in lines if line_sku == sku}

    counts: Counter[str] = Counter()
    for order_id in orders_with_sku:
        for other_order, other_sku in lines:
            if other_order == order_id and other_sku != sku:
                counts[other_sku] += 1

    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:limit]
    products = [_load_product(conn, other_sku) for other_sku, _ in ranked]
    _related_cache[key] = products
    return products


def _load_product(conn: sqlite3.Connection, sku: str) -> Product:
    row = conn.execute("SELECT sku, title, price_cents FROM products WHERE sku = ?", (sku,)).fetchone()
    return Product(*row)


def hide_banned(products: list[Product], banned_words: list[str]) -> list[Product]:
    """Drop products whose title contains a banned word (whole word, case-insensitive)."""
    visible = []
    for product in products:
        pattern = re.compile(r"\b(" + "|".join(re.escape(w) for w in banned_words) + r")\b", re.IGNORECASE)
        if not pattern.search(product.title):
            visible.append(product)
    return visible


def export_feed(conn: sqlite3.Connection) -> str:
    """Nightly CSV feed for the ads partner: sku,title,price."""
    out = "sku,title,price\n"
    for sku, title, price_cents in conn.execute("SELECT sku, title, price_cents FROM products"):
        out += f"{sku},{title},{price_cents / 100:.2f}\n"
    return out
