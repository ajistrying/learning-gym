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


def test_us_customers(db):
    check(db, 'us_customers', ['customer_id', 'name'], ordered=True, expected=[
        (17, 'Atlas Movers'),
        (2, 'Bluebird Clinics'),
        (34, 'Cascade Water'),
        (28, 'Ember Coffee Co'),
        (14, 'Granite Insurance'),
        (4, 'Harbor & Pine'),
        (13, 'Lattice Labs'),
        (10, 'Mosaic Health'),
        (1, 'Northwind Freight'),
        (30, 'Oakmont Dental'),
        (19, 'Redwood Credit Union'),
        (31, 'Riverbend Logistics'),
        (6, 'Saguaro Solar'),
        (26, 'Sprocket Works'),
        (23, 'Summit Schools'),
        (35, 'Tallgrass Farms'),
        (7, 'Tidewater Foods'),
    ])

def test_customers_missing_industry(db):
    check(db, 'customers_missing_industry', ['customer_id', 'name'], ordered=True, expected=[
        (11, 'Copperline Telecom'),
        (21, 'Cobalt Mining'),
        (27, 'Wren Legal'),
        (32, 'Starling Media'),
        (35, 'Tallgrass Farms'),
    ])

def test_not_software_customers(db):
    check(db, 'not_software_customers', ['customer_id', 'name', 'industry'], ordered=True, expected=[
        (1, 'Northwind Freight', 'Logistics'),
        (2, 'Bluebird Clinics', 'Healthcare'),
        (3, 'Kestrel Robotics', 'Manufacturing'),
        (4, 'Harbor & Pine', 'Retail'),
        (5, 'Quanta Ledger', 'Fintech'),
        (6, 'Saguaro Solar', 'Energy'),
        (7, 'Tidewater Foods', 'Retail'),
        (8, 'Brightpath Learning', 'Education'),
        (9, 'Ferro Steelworks', 'Manufacturing'),
        (10, 'Mosaic Health', 'Healthcare'),
        (11, 'Copperline Telecom', None),
        (12, 'Orbit Couriers', 'Logistics'),
        (14, 'Granite Insurance', 'Fintech'),
        (15, 'Pollen Market', 'Retail'),
        (16, 'Vireo Biotech', 'Healthcare'),
        (17, 'Atlas Movers', 'Logistics'),
        (19, 'Redwood Credit Union', 'Fintech'),
        (20, 'Juniper Hotels', 'Hospitality'),
        (21, 'Cobalt Mining', None),
        (22, 'Pebble Pay', 'Fintech'),
        (23, 'Summit Schools', 'Education'),
        (24, 'Halcyon Spa Group', 'Hospitality'),
        (25, 'Meridian Freightways', 'Logistics'),
        (27, 'Wren Legal', None),
        (28, 'Ember Coffee Co', 'Retail'),
        (29, 'Polaris Grid', 'Energy'),
        (30, 'Oakmont Dental', 'Healthcare'),
        (31, 'Riverbend Logistics', 'Logistics'),
        (32, 'Starling Media', None),
        (34, 'Cascade Water', 'Energy'),
        (35, 'Tallgrass Farms', None),
        (36, 'Zephyr Airlines', 'Hospitality'),
    ])

def test_kestrel_user_roles(db):
    check(db, 'kestrel_user_roles', ['user_id', 'email', 'role'], ordered=True, expected=[
        (9, 'vik.zhang@kestrel.ai', 'admin'),
        (10, 'vik.horvat@kestrel.ai', 'member'),
        (11, 'nora.mensah@kestrel.ai', 'member'),
        (12, 'yara.fischer@kestrel.ai', 'member'),
        (13, 'ben.costa@kestrel.ai', 'member'),
        (14, 'rosa.rossi@kestrel.ai', 'member'),
        (15, 'omar.moreau@kestrel.ai', 'member'),
        (100, ' Vik.Zhang@Kestrel.Ai ', 'member'),
        (101, 'Rosa.rossi@kestrel.ai', 'member'),
        (102, 'rosa.rossi@kestrel.ai ', 'member'),
        (104, None, 'member'),
    ])

def test_latest_users(db):
    check(db, 'latest_users', ['user_id', 'email', 'created_at'], ordered=True, expected=[
        (81, 'zoe.mensah@embercoffee.com', '2025-06-28 12:00:00'),
        (85, 'ana.okafor@oakmontdental.com', '2025-06-28 12:00:00'),
        (90, 'wei.zhang@fathom.dev', '2025-06-28 12:00:00'),
        (95, 'jade.mensah@zephyrair.com', '2025-06-28 12:00:00'),
        (89, 'nora.horvat@fathom.dev', '2025-06-20 15:15:00'),
    ])

def test_never_logged_in(db):
    check(db, 'never_logged_in', ['user_id', 'full_name'], ordered=True, expected=[
        (6, 'Wei Rossi'),
        (8, 'Omar Byrne'),
        (15, 'Omar Moreau'),
        (27, 'Omar Reyes'),
        (51, 'Ivan Diaz'),
        (52, 'Mateo Kaya'),
        (65, 'Ana Kaya'),
        (66, 'Ana Mensah'),
        (73, 'Yara Kim'),
        (75, 'Kofi Iyer'),
        (78, 'Farah Novak'),
        (82, 'Ana Iyer'),
        (91, 'Kofi Mensah'),
        (99, 'Rosa Diaz'),
        (101, 'Rosa Rossi'),
        (103, 'Elif Novak'),
    ])
