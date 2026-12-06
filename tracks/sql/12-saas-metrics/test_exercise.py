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


def test_mrr_by_month(db):
    check(db, 'mrr_by_month', ['month', 'mrr_cents', 'paying_customers'], expected=[
        ('2024-07', 925700, 26),
        ('2024-08', 918700, 26),
        ('2024-09', 908800, 25),
        ('2024-10', 1028800, 26),
        ('2024-11', 1031700, 27),
        ('2024-12', 1031700, 27),
        ('2025-01', 1031700, 27),
        ('2025-02', 1036700, 27),
        ('2025-03', 1036700, 27),
        ('2025-04', 1026800, 26),
        ('2025-05', 1023900, 25),
        ('2025-06', 1023900, 25),
    ])


def test_mrr_movements(db):
    check(db, 'mrr_movements', ['month', 'new_cents', 'expansion_cents', 'contraction_cents', 'churned_cents', 'reactivation_cents'], expected=[
        ('2024-07', 9900, 0, 0, 0, 0),
        ('2024-08', 2900, 0, 0, 9900, 0),
        ('2024-09', 0, 0, 0, 9900, 0),
        ('2024-10', 120000, 0, 0, 0, 0),
        ('2024-11', 0, 0, 0, 0, 2900),
        ('2024-12', 0, 0, 0, 0, 0),
        ('2025-01', 0, 0, 0, 0, 0),
        ('2025-02', 0, 0, 0, 4900, 9900),
        ('2025-03', 0, 0, 0, 0, 0),
        ('2025-04', 0, 0, 0, 9900, 0),
        ('2025-05', 0, 0, 0, 2900, 0),
        ('2025-06', 0, 0, 0, 0, 0),
    ])


def test_net_revenue_retention(db):
    check(db, 'net_revenue_retention', ['start_customers', 'start_mrr_cents', 'end_mrr_cents', 'nrr_pct', 'grr_pct'], params={'start_month': '2024-06-01', 'end_month': '2025-06-01'}, expected=[
        (25, 915800, 891100, 97.3, 97.3),
    ])


def test_net_revenue_retention_other_window(db):
    check(db, 'net_revenue_retention', ['start_customers', 'start_mrr_cents', 'end_mrr_cents', 'nrr_pct', 'grr_pct'], params={'start_month': '2024-01-01', 'end_month': '2025-01-01'}, expected=[
        (17, 796600, 806700, 101.3, 98.8),
    ])


def test_reactivated_customers(db):
    check(db, 'reactivated_customers', ['customer_id', 'name', 'churned_on', 'reactivated_on', 'days_away'], expected=[
        (4, 'Harbor & Pine', '2024-01-31', '2024-11-01', 275),
        (12, 'Orbit Couriers', '2024-08-31', '2025-02-01', 154),
    ])


def test_movements_reconcile_with_mrr(db):
    """The bridge must balance: MRR(m) - MRR(m-1) == new + expansion + reactivation - contraction - churn."""
    _, mrr = run(db, "mrr_by_month")
    _, moves = run(db, "mrr_movements")
    by_month = {m: v for m, v, _ in mrr}
    for month, new, exp, con, churn, react in moves:
        prev = {"2024-07": 915800}.get(month) or by_month.get(_prev_month(month))
        assert by_month[month] - prev == new + exp + react - con - churn, month


def _prev_month(m):
    y, mo = map(int, m.split("-"))
    return f"{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}"


@pytest.fixture
def db_with_plan_changes():
    """Customer 7 buys an add-on in March 2025 (expansion); customer 5 downgrades in March (contraction)."""
    conn = make_db()
    conn.executescript("""
        INSERT INTO subscriptions (subscription_id, customer_id, plan_id, status, started_at, ended_at, seats, mrr_cents)
        VALUES (900, 7, 2, 'active', '2025-03-01', NULL, 5, 5000);
        UPDATE subscriptions SET ended_at = '2025-02-28', status = 'canceled' WHERE subscription_id = 7;
        INSERT INTO subscriptions (subscription_id, customer_id, plan_id, status, started_at, ended_at, seats, mrr_cents)
        VALUES (901, 5, 2, 'active', '2025-03-01', NULL, 25, 20000);
    """)
    yield conn
    conn.close()


def test_movements_split_expansion_and_contraction(db_with_plan_changes):
    _, moves = run(db_with_plan_changes, "mrr_movements")
    march = [r for r in moves if r[0] == "2025-03"]
    assert march == [("2025-03", 0, 5000, 7900, 0, 0)], march


def test_nrr_counts_expansion_but_grr_does_not(db_with_plan_changes):
    _, rows = run(db_with_plan_changes, "net_revenue_retention", {"start_month": "2024-06-01", "end_month": "2025-06-01"})
    assert rows == [(25, 915800, 888200, 97.0, 96.4)], rows
