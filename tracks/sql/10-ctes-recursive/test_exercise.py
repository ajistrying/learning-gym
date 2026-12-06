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
EXTRA_SETUP = '\n-- Added by the tests (not in seed.sql): parent/child accounts after some acquisitions.\nCREATE TABLE IF NOT EXISTS account_parents (\n  customer_id        INTEGER PRIMARY KEY REFERENCES customers(customer_id),\n  parent_customer_id INTEGER NOT NULL REFERENCES customers(customer_id)\n);\nINSERT OR IGNORE INTO account_parents (customer_id, parent_customer_id) VALUES\n  (9, 3), (16, 3), (21, 9), (29, 16), (26, 21), (10, 2);\n'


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


def test_june_daily_active_customers(db):
    check(db, 'june_daily_active_customers', ['day', 'active_customers'], expected=[
        ('2025-06-01', 5),
        ('2025-06-02', 5),
        ('2025-06-03', 6),
        ('2025-06-04', 2),
        ('2025-06-05', 3),
        ('2025-06-06', 4),
        ('2025-06-07', 7),
        ('2025-06-08', 5),
        ('2025-06-09', 4),
        ('2025-06-10', 5),
        ('2025-06-11', 0),
        ('2025-06-12', 6),
        ('2025-06-13', 2),
        ('2025-06-14', 2),
        ('2025-06-15', 4),
        ('2025-06-16', 7),
        ('2025-06-17', 4),
        ('2025-06-18', 4),
        ('2025-06-19', 5),
        ('2025-06-20', 6),
        ('2025-06-21', 1),
        ('2025-06-22', 1),
        ('2025-06-23', 6),
        ('2025-06-24', 2),
        ('2025-06-25', 5),
        ('2025-06-26', 5),
        ('2025-06-27', 3),
        ('2025-06-28', 1),
        ('2025-06-29', 5),
        ('2025-06-30', 2),
    ])


def test_active_streaks(db):
    check(db, 'active_streaks', ['customer_id', 'streak_start', 'streak_end', 'days'], expected=[
        (3, '2025-05-01', '2025-05-06', 6),
        (3, '2025-06-06', '2025-06-08', 3),
        (3, '2025-06-18', '2025-06-20', 3),
        (9, '2025-05-12', '2025-05-14', 3),
        (9, '2025-05-26', '2025-05-28', 3),
        (21, '2025-06-07', '2025-06-09', 3),
    ])


def test_account_tree_kestrel(db):
    check(db, 'account_tree', ['customer_id', 'depth', 'path'], params={'root_customer_id': 3}, expected=[
        (3, 0, 'Kestrel Robotics'),
        (9, 1, 'Kestrel Robotics > Ferro Steelworks'),
        (21, 2, 'Kestrel Robotics > Ferro Steelworks > Cobalt Mining'),
        (26, 3, 'Kestrel Robotics > Ferro Steelworks > Cobalt Mining > Sprocket Works'),
        (16, 1, 'Kestrel Robotics > Vireo Biotech'),
        (29, 2, 'Kestrel Robotics > Vireo Biotech > Polaris Grid'),
    ])


def test_account_tree_subtree(db):
    check(db, 'account_tree', ['customer_id', 'depth', 'path'], params={'root_customer_id': 9}, expected=[
        (9, 0, 'Ferro Steelworks'),
        (21, 1, 'Ferro Steelworks > Cobalt Mining'),
        (26, 2, 'Ferro Steelworks > Cobalt Mining > Sprocket Works'),
    ])


def test_account_tree_leaf(db):
    check(db, 'account_tree', ['customer_id', 'depth', 'path'], params={'root_customer_id': 26}, expected=[
        (26, 0, 'Sprocket Works'),
    ])


def test_tree_mrr_rollup_kestrel(db):
    check(db, 'tree_mrr_rollup', ['accounts', 'total_mrr_cents'], params={'root_customer_id': 3}, expected=[
        (6, 608900),
    ])


def test_tree_mrr_rollup_bluebird(db):
    check(db, 'tree_mrr_rollup', ['accounts', 'total_mrr_cents'], params={'root_customer_id': 2}, expected=[
        (2, 59800),
    ])


def test_account_tree_has_no_hardcoded_depth(db):
    """A fourth level added later must show up without changing the query."""
    db.execute("INSERT INTO account_parents (customer_id, parent_customer_id) VALUES (35, 26)")
    try:
        _, rows = run(db, "account_tree", {"root_customer_id": 3})
        assert (35, 4, "Kestrel Robotics > Ferro Steelworks > Cobalt Mining > Sprocket Works > Tallgrass Farms") in rows
    finally:
        db.execute("DELETE FROM account_parents WHERE customer_id = 35")
