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


def test_user_events(db):
    check(db, 'user_events', ['event_id', 'event_type', 'occurred_at'], params={'user_id': 41}, expected=[
        (1, 'invite_sent', '2025-05-01 04:57:00'),
        (186, 'login', '2025-06-05T07:13:00'),
        (240, 'api_call', '2025-06-16 22:05:00'),
    ])


def test_invoices_issued_in_month(db):
    check(db, 'invoices_issued_in_month', ['invoice_id', 'customer_id', 'amount_cents'], params={'month_start': '2025-06-01'}, expected=[
        (6, 1, 29900),
        (12, 2, 29900),
        (18, 3, 189000),
        (24, 4, 2900),
        (30, 5, 27900),
        (36, 6, 9900),
        (42, 7, 9900),
        (48, 9, 150000),
        (54, 10, 29900),
        (60, 11, 4900),
        (65, 12, 9900),
        (71, 13, 9900),
        (77, 14, 29900),
        (83, 16, 240000),
        (89, 17, 2900),
        (98, 19, 29900),
        (104, 20, 8900),
        (110, 22, 2900),
        (116, 23, 9900),
        (122, 25, 29900),
        (129, 27, 2900),
        (135, 28, 2900),
        (141, 29, 29900),
        (147, 31, 9900),
        (157, 36, 120000),
    ])


def test_invoices_issued_in_february(db):
    check(db, 'invoices_issued_in_month', ['invoice_id', 'customer_id', 'amount_cents'], params={'month_start': '2025-02-01'}, expected=[
        (2, 1, 29900),
        (8, 2, 29900),
        (14, 3, 189000),
        (20, 4, 2900),
        (26, 5, 27900),
        (32, 6, 9900),
        (38, 7, 9900),
        (44, 9, 150000),
        (50, 10, 29900),
        (56, 11, 4900),
        (61, 12, 9900),
        (67, 13, 9900),
        (73, 14, 29900),
        (79, 16, 240000),
        (85, 17, 2900),
        (91, 18, 9900),
        (94, 19, 29900),
        (100, 20, 8900),
        (106, 22, 2900),
        (112, 23, 9900),
        (118, 25, 29900),
        (125, 27, 2900),
        (131, 28, 2900),
        (137, 29, 29900),
        (143, 31, 9900),
        (149, 33, 2900),
        (153, 36, 120000),
        (158, 3, 450000),
    ])


def test_open_invoices_for_customer(db):
    check(db, 'open_invoices_for_customer', ['invoice_id', 'due_at', 'amount_cents'], params={'customer_id': 6}, expected=[
        (34, '2025-05-01', 9900),
        (35, '2025-05-31', 9900),
        (36, '2025-07-01', 9900),
    ])


def test_payments_for_invoice(db):
    check(db, 'payments_for_invoice', ['paid_at', 'amount_cents'], params={'invoice_id': 1}, expected=[
        ('2025-01-09 18:04:00', 14950),
        ('2025-01-12 18:04:00', 14950),
    ])


def test_user_by_email_messy_input(db):
    check(db, 'user_by_email', ['user_id', 'customer_id'], params={'email': '  Rosa.Rossi@KESTREL.ai'}, expected=[
        (14, 3),
        (101, 3),
        (102, 3),
    ])


def plan(db, name, params):
    return " | ".join(r[-1] for r in db.execute("EXPLAIN QUERY PLAN " + QUERIES[name], params))


@pytest.fixture(scope="module", autouse=True)
def indexes(db):
    assert "indexes" in QUERIES, "exercise.sql has no `-- name: indexes` block"
    db.executescript(QUERIES["indexes"])


PLAN_CASES = {
    # query: (params, must appear in the plan, must NOT appear)
    "user_events": ({"user_id": 41}, ["SEARCH events USING", "(user_id=?)"], ["SCAN events", "TEMP B-TREE"]),
    "invoices_issued_in_month": ({"month_start": "2025-06-01"}, ["SEARCH invoices USING", "issued_at>"], ["SCAN invoices"]),
    "open_invoices_for_customer": ({"customer_id": 6}, ["SEARCH invoices USING", "customer_id=? AND status=?"],
                                   ["SCAN invoices", "TEMP B-TREE"]),
    "payments_for_invoice": ({"invoice_id": 1}, ["USING COVERING INDEX", "(invoice_id=?)"], ["SCAN payments", "TEMP B-TREE"]),
    "user_by_email": ({"email": "x@y.com"}, ["SEARCH users USING INDEX"], ["SCAN users"]),
}


@pytest.mark.parametrize("name", list(PLAN_CASES))
def test_plan_uses_an_index(db, name):
    params, must, must_not = PLAN_CASES[name]
    p = plan(db, name, params)
    for s in must:
        assert s in p, f"{name}: expected {s!r} in the query plan, got: {p}"
    for s in must_not:
        assert s not in p, f"{name}: {s!r} should be gone from the query plan, got: {p}"
