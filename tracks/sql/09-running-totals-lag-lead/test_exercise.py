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


def test_monthly_cash_running_total(db):
    check(db, 'monthly_cash_running_total', ['month', 'net_cents', 'running_total_cents'], expected=[
        ('2025-01', 871900, 871900),
        ('2025-02', 1486700, 2358600),
        ('2025-03', 970225, 3328825),
        ('2025-04', 827200, 4156025),
        ('2025-05', 851300, 5007325),
        ('2025-06', 467700, 5475025),
    ])


def test_daily_logins_moving_avg(db):
    check(db, 'daily_logins_moving_avg', ['day', 'logins', 'avg_last_7_rows', 'avg_last_7_days'], expected=[
        ('2025-05-02', 3, 3.0, 0.43),
        ('2025-05-03', 2, 2.5, 0.71),
        ('2025-05-04', 4, 3.0, 1.29),
        ('2025-05-05', 5, 3.5, 2.0),
        ('2025-05-06', 2, 3.2, 2.29),
        ('2025-05-07', 5, 3.5, 3.0),
        ('2025-05-09', 2, 3.29, 2.86),
        ('2025-05-10', 1, 3.0, 2.71),
        ('2025-05-11', 2, 3.0, 2.43),
        ('2025-05-12', 1, 2.57, 1.86),
        ('2025-05-13', 2, 2.14, 1.86),
        ('2025-05-14', 1, 2.0, 1.29),
        ('2025-05-16', 1, 1.43, 1.14),
        ('2025-05-17', 1, 1.29, 1.14),
        ('2025-05-18', 3, 1.57, 1.29),
        ('2025-05-19', 2, 1.57, 1.43),
        ('2025-05-20', 2, 1.71, 1.43),
        ('2025-05-21', 1, 1.57, 1.43),
        ('2025-05-22', 2, 1.71, 1.71),
        ('2025-05-23', 1, 1.71, 1.71),
        ('2025-05-26', 2, 1.86, 1.14),
        ('2025-05-27', 3, 1.86, 1.29),
        ('2025-05-28', 1, 1.71, 1.29),
        ('2025-05-30', 3, 1.86, 1.29),
        ('2025-05-31', 3, 2.14, 1.71),
        ('2025-06-01', 1, 2.0, 1.86),
        ('2025-06-02', 3, 2.29, 2.0),
        ('2025-06-03', 2, 2.29, 1.86),
        ('2025-06-04', 2, 2.14, 2.0),
        ('2025-06-05', 1, 2.14, 2.14),
        ('2025-06-06', 3, 2.14, 2.14),
        ('2025-06-07', 3, 2.14, 2.14),
        ('2025-06-08', 2, 2.29, 2.29),
        ('2025-06-09', 3, 2.29, 2.29),
        ('2025-06-10', 3, 2.43, 2.43),
        ('2025-06-12', 3, 2.57, 2.43),
        ('2025-06-14', 1, 2.57, 1.71),
        ('2025-06-15', 2, 2.43, 1.71),
        ('2025-06-16', 3, 2.43, 1.71),
        ('2025-06-17', 1, 2.29, 1.43),
        ('2025-06-19', 1, 2.0, 1.14),
        ('2025-06-20', 2, 1.86, 1.43),
        ('2025-06-25', 1, 1.57, 0.57),
        ('2025-06-26', 3, 1.86, 0.86),
        ('2025-06-28', 1, 1.71, 0.71),
        ('2025-06-29', 4, 1.86, 1.29),
        ('2025-06-30', 1, 1.86, 1.43),
    ])


def test_mom_cash_change(db):
    check(db, 'mom_cash_change', ['month', 'net_cents', 'prev_net_cents', 'change_pct'], expected=[
        ('2025-01', 871900, None, None),
        ('2025-02', 1486700, 871900, 70.5),
        ('2025-03', 970225, 1486700, -34.7),
        ('2025-04', 827200, 970225, -14.7),
        ('2025-05', 851300, 827200, 2.9),
        ('2025-06', 467700, 851300, -45.1),
    ])


def test_repeat_tickets_within_week(db):
    check(db, 'repeat_tickets_within_week', ['customer_id', 'ticket_id', 'next_ticket_id', 'days_to_next'], expected=[
        (3, 6, 8, 6.0),
        (3, 7, 9, 1.8),
        (3, 8, 11, 3.1),
        (6, 22, 21, 2.4),
        (9, 25, 26, 1.7),
        (9, 26, 27, 4.1),
        (13, 31, 30, 5.8),
        (16, 35, 36, 1.9),
        (28, 54, 51, 2.8),
    ])
