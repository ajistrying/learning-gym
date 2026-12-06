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


def test_tickets_by_priority(db):
    check(db, 'tickets_by_priority', ['priority', 'n_tickets'], ordered=True, expected=[
        ('high', 14),
        ('low', 9),
        ('normal', 26),
        ('unset', 11),
        ('urgent', 2),
    ])

def test_ticket_priority_pivot(db):
    check(db, 'ticket_priority_pivot', ['customer_id', 'n_low', 'n_normal', 'n_high', 'n_urgent', 'n_unset'], ordered=True, expected=[
        (2, 0, 3, 1, 0, 1),
        (3, 1, 2, 4, 0, 2),
        (4, 1, 0, 0, 0, 1),
        (5, 0, 0, 1, 0, 0),
        (6, 1, 3, 1, 0, 1),
        (9, 0, 4, 0, 0, 1),
        (10, 0, 0, 0, 0, 1),
        (13, 1, 0, 1, 0, 0),
        (14, 0, 2, 0, 0, 0),
        (16, 0, 2, 0, 1, 1),
        (17, 1, 1, 1, 0, 0),
        (19, 1, 1, 1, 0, 0),
        (20, 1, 0, 1, 0, 0),
        (22, 0, 1, 0, 0, 0),
        (23, 0, 1, 0, 0, 0),
        (25, 1, 0, 1, 0, 0),
        (26, 0, 1, 0, 0, 0),
        (28, 0, 1, 0, 0, 3),
        (30, 0, 2, 0, 1, 0),
        (31, 1, 0, 2, 0, 0),
        (36, 0, 2, 0, 0, 0),
    ])

def test_open_invoice_aging(db):
    check(db, 'open_invoice_aging', ['invoice_id', 'days_overdue', 'bucket'], ordered=True, expected=[
        (18, 0, 'not due'),
        (34, 61, '61+'),
        (35, 31, '31-60'),
        (36, 0, 'not due'),
        (48, 0, 'not due'),
        (89, 0, 'not due'),
        (98, 0, 'not due'),
        (110, 0, 'not due'),
        (116, 0, 'not due'),
        (133, 61, '61+'),
        (134, 31, '31-60'),
        (135, 0, 'not due'),
        (160, 12, '1-30'),
    ])

def test_new_users_by_month(db):
    check(db, 'new_users_by_month', ['month', 'n_users'], ordered=True, expected=[
        ('2025-01', 4),
        ('2025-03', 3),
        ('2025-04', 6),
        ('2025-05', 2),
        ('2025-06', 6),
    ])

def test_top_email_domains(db):
    check(db, 'top_email_domains', ['domain', 'n_users'], ordered=True, expected=[
        ('kestrel.ai', 10),
        ('bluebirdclinics.com', 6),
        ('ferrosteel.de', 6),
        ('vireobio.com', 6),
        ('mosaichealth.org', 5),
    ])

def test_ticket_resolution_hours(db):
    check(db, 'ticket_resolution_hours', ['ticket_id', 'hours_to_close', 'sla'], ordered=True, expected=[
        (6, 213.0, 'breached'),
        (7, None, 'open'),
        (8, 113.0, 'breached'),
        (9, 130.0, 'breached'),
        (10, 136.0, 'breached'),
        (11, 47.0, 'within_sla'),
        (12, 54.0, 'within_sla'),
        (13, 224.0, 'breached'),
        (14, None, 'open'),
    ])
