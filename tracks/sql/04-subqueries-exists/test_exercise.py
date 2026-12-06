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


@pytest.fixture(scope="module")
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript((HERE / "seed.sql").read_text())
    yield conn
    conn.close()


QUERIES = parse_queries(HERE / "exercise.sql")


def norm(rows):
    return [tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in rows]


def check(db, name, columns, ordered, expected):
    assert name in QUERIES, f"exercise.sql has no `-- name: {name}` block"
    cur = db.execute(QUERIES[name])
    got = norm(cur.fetchall())
    got_cols = [d[0] for d in cur.description or []]
    assert got_cols == columns, f"{name}: columns are {got_cols}, expected {columns} (use AS to name them)"
    if not ordered:
        got, expected = sorted(got, key=repr), sorted(expected, key=repr)
    if got != expected:
        missing = [r for r in expected if r not in got][:5]
        extra = [r for r in got if r not in expected][:5]
        hint = f"missing e.g. {missing}; unexpected e.g. {extra}" if missing or extra else "same rows, wrong order"
        pytest.fail(f"{name}: got {len(got)} rows, expected {len(expected)}. {hint}")


def test_above_average_invoices(db):
    check(db, 'above_average_invoices', ['invoice_id', 'customer_id', 'amount_cents'], ordered=True, expected=[
        (158, 3, 450000),
        (78, 16, 240000),
        (79, 16, 240000),
        (80, 16, 240000),
        (81, 16, 240000),
        (82, 16, 240000),
        (83, 16, 240000),
        (13, 3, 189000),
        (14, 3, 189000),
        (15, 3, 189000),
        (16, 3, 189000),
        (17, 3, 189000),
        (18, 3, 189000),
        (43, 9, 150000),
        (44, 9, 150000),
        (45, 9, 150000),
        (46, 9, 150000),
        (47, 9, 150000),
        (48, 9, 150000),
        (159, 9, 125000),
        (152, 36, 120000),
        (153, 36, 120000),
        (154, 36, 120000),
        (155, 36, 120000),
        (156, 36, 120000),
        (157, 36, 120000),
        (160, 16, 80000),
    ])

def test_customers_with_open_invoices(db):
    check(db, 'customers_with_open_invoices', ['customer_id', 'name'], ordered=True, expected=[
        (3, 'Kestrel Robotics'),
        (6, 'Saguaro Solar'),
        (9, 'Ferro Steelworks'),
        (16, 'Vireo Biotech'),
        (17, 'Atlas Movers'),
        (19, 'Redwood Credit Union'),
        (22, 'Pebble Pay'),
        (23, 'Summit Schools'),
        (28, 'Ember Coffee Co'),
    ])

def test_users_who_never_opened_a_ticket(db):
    check(db, 'users_who_never_opened_a_ticket', ['user_id'], ordered=True, expected=[
        (1,),
        (2,),
        (3,),
        (5,),
        (8,),
        (9,),
        (10,),
        (13,),
        (17,),
        (18,),
        (19,),
        (24,),
        (25,),
        (26,),
        (27,),
        (28,),
        (29,),
        (30,),
        (31,),
        (34,),
        (35,),
        (37,),
        (38,),
        (39,),
        (40,),
        (41,),
        (42,),
        (43,),
        (44,),
        (45,),
        (47,),
        (48,),
        (49,),
        (51,),
        (55,),
        (56,),
        (59,),
        (60,),
        (61,),
        (64,),
        (67,),
        (68,),
        (69,),
        (71,),
        (74,),
        (76,),
        (77,),
        (78,),
        (79,),
        (82,),
        (83,),
        (84,),
        (88,),
        (89,),
        (90,),
        (91,),
        (92,),
        (93,),
        (94,),
        (95,),
        (98,),
        (99,),
        (100,),
        (103,),
        (105,),
    ])

def test_latest_subscription(db):
    check(db, 'latest_subscription', ['customer_id', 'subscription_id', 'plan_id', 'status'], ordered=True, expected=[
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

def test_german_customer_ticket_counts(db):
    check(db, 'german_customer_ticket_counts', ['name', 'n_tickets'], ordered=True, expected=[
        ('Fathom Analytics', 0),
        ('Ferro Steelworks', 5),
        ('Kestrel Robotics', 9),
        ('Meridian Freightways', 2),
    ])

def test_customers_on_enterprise_plans(db):
    check(db, 'customers_on_enterprise_plans', ['customer_id', 'name'], ordered=True, expected=[
        (3, 'Kestrel Robotics'),
        (9, 'Ferro Steelworks'),
        (16, 'Vireo Biotech'),
        (36, 'Zephyr Airlines'),
    ])
