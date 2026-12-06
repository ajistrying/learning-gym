"""Grades exercise.sql: each named query runs against seed.sql in a fresh in-memory SQLite database."""
import re
import sqlite3
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def parse_queries(path):
    """Split a .sql file into {name: sql} on `-- name: <name>` lines."""
    queries, name = {}, None
    for line in Path(path).read_text().splitlines():
        m = re.match(r"\s*--\s*name:\s*(\w+)\s*$", line)
        if m:
            name = m.group(1)
            queries[name] = []
        elif name:
            queries[name].append(line)
    return {k: "\n".join(v).strip() for k, v in queries.items()}


QUERIES = parse_queries(HERE / "exercise.sql")
EXTRA_SETUP = ''


def make_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript((HERE / "seed.sql").read_text())
    conn.executescript(EXTRA_SETUP)
    return conn


@pytest.fixture(scope="module")
def db():
    conn = make_db()
    yield conn
    conn.close()


def norm(rows):
    return [tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in rows]


def run(db, name, params=None):
    assert name in QUERIES, f"exercise.sql has no `-- name: {name}` block"
    cur = db.execute(QUERIES[name], params or {})
    return [d[0] for d in cur.description or []], norm(cur.fetchall())


def check(db, name, columns, expected, params=None):
    got_cols, got = run(db, name, params)
    assert got_cols == columns, f"{name}: columns are {got_cols}, expected {columns} (use AS to name them)"
    if got != expected:
        missing = [r for r in expected if r not in got][:5]
        extra = [r for r in got if r not in expected][:5]
        hint = f"missing e.g. {missing}; unexpected e.g. {extra}" if missing or extra else "same rows, wrong order"
        pytest.fail(f"{name}{' ' + repr(params) if params else ''}: got {len(got)} rows, expected {len(expected)}. {hint}")


def test_latest_subscription_per_customer(db):
    check(db, 'latest_subscription_per_customer', ['customer_id', 'subscription_id', 'plan_id', 'status'], expected=[
        (1, 2, 3, 'active'),
        (2, 3, 3, 'active'),
        (3, 4, 4, 'active'),
        (4, 6, 1, 'active'),
        (5, 7, 3, 'active'),
        (6, 8, 2, 'past_due'),
        (7, 9, 2, 'active'),
        (8, 10, 1, 'canceled'),
        (9, 11, 4, 'active'),
        (10, 12, 3, 'active'),
        (11, 13, 5, 'active'),
        (12, 15, 2, 'active'),
        (13, 17, 2, 'active'),
        (14, 18, 3, 'active'),
        (16, 19, 4, 'active'),
        (17, 20, 1, 'active'),
        (18, 21, 2, 'canceled'),
        (19, 22, 3, 'active'),
        (20, 23, 2, 'active'),
        (21, 24, 2, 'canceled'),
        (22, 25, 1, 'active'),
        (23, 26, 2, 'active'),
        (25, 27, 3, 'active'),
        (26, 28, 5, 'canceled'),
        (27, 29, 1, 'active'),
        (28, 30, 1, 'past_due'),
        (29, 31, 3, 'active'),
        (30, 32, 2, 'trialing'),
        (31, 33, 2, 'active'),
        (33, 34, 1, 'canceled'),
        (34, 35, 2, 'trialing'),
        (36, 36, 4, 'active'),
    ])


def test_mrr_rank_within_plan(db):
    check(db, 'mrr_rank_within_plan', ['plan_name', 'customer_id', 'mrr_cents', 'mrr_rank', 'mrr_dense_rank'], expected=[
        ('Business', 1, 29900, 1, 1),
        ('Business', 2, 29900, 1, 1),
        ('Business', 10, 29900, 1, 1),
        ('Business', 14, 29900, 1, 1),
        ('Business', 19, 29900, 1, 1),
        ('Business', 25, 29900, 1, 1),
        ('Business', 29, 29900, 1, 1),
        ('Business', 5, 27900, 8, 2),
        ('Team', 7, 9900, 1, 1),
        ('Team', 12, 9900, 1, 1),
        ('Team', 13, 9900, 1, 1),
        ('Team', 23, 9900, 1, 1),
        ('Team', 31, 9900, 1, 1),
        ('Team', 20, 8900, 6, 2),
    ])


def test_top2_customers_by_country(db):
    check(db, 'top2_customers_by_country', ['country', 'customer_id', 'net_paid_cents', 'rn'], expected=[
        ('BR', 36, 360000, 1),
        ('BR', 12, 49500, 2),
        ('CA', 29, 179400, 1),
        ('CA', 18, 27225, 2),
        ('DE', 3, 1017000, 1),
        ('DE', 9, 875000, 2),
        ('ES', 20, 44500, 1),
        ('GB', 16, 1440000, 1),
        ('GB', 5, 167400, 2),
        ('US', 2, 194400, 1),
        ('US', 1, 179400, 2),
    ])


def test_june_invoice_share(db):
    check(db, 'june_invoice_share', ['invoice_id', 'customer_id', 'amount_cents', 'month_total_cents', 'pct_of_month'], expected=[
        (83, 16, 240000, 895000, 26.82),
        (18, 3, 189000, 895000, 21.12),
        (48, 9, 150000, 895000, 16.76),
        (6, 1, 29900, 895000, 3.34),
        (12, 2, 29900, 895000, 3.34),
        (54, 10, 29900, 895000, 3.34),
        (77, 14, 29900, 895000, 3.34),
        (98, 19, 29900, 895000, 3.34),
        (122, 25, 29900, 895000, 3.34),
        (141, 29, 29900, 895000, 3.34),
        (30, 5, 27900, 895000, 3.12),
        (36, 6, 9900, 895000, 1.11),
        (42, 7, 9900, 895000, 1.11),
        (65, 12, 9900, 895000, 1.11),
        (71, 13, 9900, 895000, 1.11),
        (116, 23, 9900, 895000, 1.11),
        (147, 31, 9900, 895000, 1.11),
        (60, 11, 4900, 895000, 0.55),
        (24, 4, 2900, 895000, 0.32),
        (89, 17, 2900, 895000, 0.32),
        (110, 22, 2900, 895000, 0.32),
        (129, 27, 2900, 895000, 0.32),
        (135, 28, 2900, 895000, 0.32),
    ])
