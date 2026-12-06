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


def test_users_per_customer(db):
    check(db, 'users_per_customer', ['customer_id', 'n_users', 'n_with_email', 'n_with_role'], ordered=True, expected=[
        (1, 4, 4, 3),
        (2, 6, 6, 5),
        (3, 11, 10, 8),
        (4, 4, 4, 4),
        (5, 2, 2, 2),
        (6, 3, 3, 3),
        (7, 1, 1, 1),
        (8, 3, 3, 3),
        (9, 7, 6, 5),
        (10, 5, 5, 4),
        (11, 4, 4, 3),
        (12, 3, 3, 3),
        (13, 1, 1, 1),
        (14, 4, 4, 3),
        (15, 1, 1, 1),
        (16, 6, 6, 3),
        (17, 1, 1, 1),
        (18, 3, 3, 3),
        (19, 3, 3, 2),
        (20, 2, 2, 2),
        (21, 3, 3, 3),
        (22, 2, 2, 2),
        (23, 1, 1, 1),
        (25, 2, 2, 2),
        (26, 3, 3, 3),
        (27, 2, 2, 2),
        (28, 3, 3, 3),
        (29, 2, 2, 2),
        (30, 2, 2, 2),
        (31, 1, 1, 1),
        (32, 1, 1, 1),
        (33, 4, 4, 3),
        (34, 1, 1, 1),
        (36, 4, 4, 2),
    ])

def test_payments_by_method(db):
    check(db, 'payments_by_method', ['method', 'n_payments', 'net_cents'], ordered=True, expected=[
        (None, 7, 284400),
        ('ach', 25, 404600),
        ('card', 71, 958025),
        ('wire', 51, 3828000),
    ])

def test_plan_history(db):
    check(db, 'plan_history', ['customer_id', 'n_subscriptions', 'n_distinct_plans'], ordered=True, expected=[
        (1, 2, 2),
        (4, 2, 1),
        (12, 2, 1),
        (13, 2, 2),
    ])

def test_busy_customers(db):
    check(db, 'busy_customers', ['customer_id', 'n_tickets'], ordered=True, expected=[
        (3, 9),
        (6, 6),
        (2, 5),
        (9, 5),
        (16, 4),
        (28, 4),
    ])

def test_csat_summary(db):
    check(db, 'csat_summary', ['n_tickets', 'n_rated', 'avg_csat', 'avg_csat_if_null_were_zero'], ordered=False, expected=[
        (62, 24, 3.08, 1.19),
    ])

def test_invoice_status_totals(db):
    check(db, 'invoice_status_totals', ['status', 'n_invoices', 'n_customers', 'total_cents'], ordered=True, expected=[
        ('paid', 140, 28, 6125400),
        ('open', 13, 9, 503000),
        ('void', 8, 6, 221300),
    ])
