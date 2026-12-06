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


def test_cohort_retention(db):
    check(db, 'cohort_retention', ['cohort', 'months_since', 'eligible', 'retained', 'retention_pct'], expected=[
        ('2023-Q1', 0, 3, 3, 100.0),
        ('2023-Q1', 3, 3, 3, 100.0),
        ('2023-Q1', 6, 3, 3, 100.0),
        ('2023-Q1', 12, 3, 3, 100.0),
        ('2023-Q2', 0, 5, 5, 100.0),
        ('2023-Q2', 3, 5, 5, 100.0),
        ('2023-Q2', 6, 5, 5, 100.0),
        ('2023-Q2', 12, 5, 3, 60.0),
        ('2023-Q3', 0, 5, 5, 100.0),
        ('2023-Q3', 3, 5, 5, 100.0),
        ('2023-Q3', 6, 5, 5, 100.0),
        ('2023-Q3', 12, 5, 4, 80.0),
        ('2023-Q4', 0, 4, 4, 100.0),
        ('2023-Q4', 3, 4, 4, 100.0),
        ('2023-Q4', 6, 4, 4, 100.0),
        ('2023-Q4', 12, 4, 4, 100.0),
        ('2024-Q1', 0, 5, 5, 100.0),
        ('2024-Q1', 3, 5, 5, 100.0),
        ('2024-Q1', 6, 5, 4, 80.0),
        ('2024-Q1', 12, 5, 4, 80.0),
        ('2024-Q2', 0, 5, 5, 100.0),
        ('2024-Q2', 3, 5, 5, 100.0),
        ('2024-Q2', 6, 5, 5, 100.0),
        ('2024-Q2', 12, 5, 4, 80.0),
        ('2024-Q3', 0, 2, 2, 100.0),
        ('2024-Q3', 3, 2, 2, 100.0),
        ('2024-Q3', 6, 2, 2, 100.0),
        ('2024-Q4', 0, 1, 1, 100.0),
        ('2024-Q4', 3, 1, 1, 100.0),
        ('2024-Q4', 6, 1, 1, 100.0),
    ])


def test_retention_matrix(db):
    check(db, 'retention_matrix', ['cohort', 'm0', 'm3', 'm6', 'm12'], expected=[
        ('2023-Q1', 100.0, 100.0, 100.0, 100.0),
        ('2023-Q2', 100.0, 100.0, 100.0, 60.0),
        ('2023-Q3', 100.0, 100.0, 100.0, 80.0),
        ('2023-Q4', 100.0, 100.0, 100.0, 100.0),
        ('2024-Q1', 100.0, 100.0, 80.0, 80.0),
        ('2024-Q2', 100.0, 100.0, 100.0, 80.0),
        ('2024-Q3', 100.0, 100.0, 100.0, None),
        ('2024-Q4', 100.0, 100.0, 100.0, None),
    ])


def test_activation_funnel_7_days(db):
    check(db, 'activation_funnel', ['logged_in', 'viewed_dashboard', 'created_report'], params={'window_days': 7}, expected=[
        (58, 5, 0),
    ])


def test_activation_funnel_30_days(db):
    check(db, 'activation_funnel', ['logged_in', 'viewed_dashboard', 'created_report'], params={'window_days': 30}, expected=[
        (58, 12, 1),
    ])
