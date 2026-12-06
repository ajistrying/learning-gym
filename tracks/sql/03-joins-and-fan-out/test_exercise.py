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


def test_active_subscription_plans(db):
    check(db, 'active_subscription_plans', ['customer', 'plan', 'seats'], ordered=True, expected=[
        ('Atlas Movers', 'Starter', 2),
        ('Bluebird Clinics', 'Business', 85),
        ('Copperline Telecom', 'Legacy Pro', 8),
        ('Ferro Steelworks', 'Enterprise', 250),
        ('Granite Insurance', 'Business', 45),
        ('Harbor & Pine', 'Starter', 5),
        ('Juniper Hotels', 'Team', 14),
        ('Kestrel Robotics', 'Enterprise', 400),
        ('Lattice Labs', 'Team', 25),
        ('Meridian Freightways', 'Business', 55),
        ('Mosaic Health', 'Business', 90),
        ('Northwind Freight', 'Business', 60),
        ('Orbit Couriers', 'Team', 20),
        ('Pebble Pay', 'Starter', 5),
        ('Polaris Grid', 'Business', 80),
        ('Quanta Ledger', 'Business', 70),
        ('Redwood Credit Union', 'Business', 100),
        ('Riverbend Logistics', 'Team', 19),
        ('Summit Schools', 'Team', 25),
        ('Tidewater Foods', 'Team', 22),
        ('Vireo Biotech', 'Enterprise', 600),
        ('Wren Legal', 'Starter', 3),
        ('Zephyr Airlines', 'Enterprise', 320),
    ])

def test_billing_tickets(db):
    check(db, 'billing_tickets', ['ticket_id', 'customer', 'opened_by'], ordered=True, expected=[
        (5, 'Bluebird Clinics', 'nora.diaz@bluebirdclinics.com'),
        (11, 'Kestrel Robotics', 'rosa.rossi@kestrel.ai'),
        (14, 'Kestrel Robotics', None),
        (20, 'Saguaro Solar', 'yara.horvat@saguarosolar.com'),
        (22, 'Saguaro Solar', 'ivan.patel@saguarosolar.com'),
        (26, 'Ferro Steelworks', 'ben.kim@ferrosteel.de'),
        (44, 'Juniper Hotels', 'ana.mensah@juniperhotels.com'),
        (45, 'Juniper Hotels', 'ana.kaya@juniperhotels.com'),
        (47, 'Summit Schools', 'ivan.fischer@summitschools.org'),
        (51, 'Ember Coffee Co', None),
        (55, 'Oakmont Dental', 'elif.patel@oakmontdental.com'),
    ])

def test_customers_without_subscriptions(db):
    check(db, 'customers_without_subscriptions', ['customer_id', 'name'], ordered=True, expected=[
        (15, 'Pollen Market'),
        (24, 'Halcyon Spa Group'),
        (32, 'Starling Media'),
        (35, 'Tallgrass Farms'),
    ])

def test_users_without_events(db):
    check(db, 'users_without_events', ['user_id', 'email'], ordered=True, expected=[
        (6, 'wei.rossi@bluebirdclinics.com'),
        (8, 'omar.byrne@bluebirdclinics.com'),
        (15, 'omar.moreau@kestrel.ai'),
        (27, 'omar.reyes@brightpath.edu'),
        (34, 'yara.iyer@mosaichealth.org'),
        (51, 'ivan.diaz@pollenmarket.com'),
        (52, 'mateo.kaya@vireobio.com'),
        (64, 'mateo.costa@redwoodcu.org'),
        (65, 'ana.kaya@juniperhotels.com'),
        (66, 'ana.mensah@juniperhotels.com'),
        (73, 'yara.kim@meridianfw.com'),
        (75, 'kofi.iyer@sprocketworks.io'),
        (78, 'farah.novak@wrenlegal.com'),
        (82, 'ana.iyer@embercoffee.com'),
        (91, 'kofi.mensah@fathom.dev'),
        (93, 'sam.fischer@cascadewater.org'),
        (97, 'chloe.reyes@zephyrair.com'),
        (99, 'ROSA.DIAZ@BLUEBIRDCLINICS.COM'),
        (101, 'Rosa.rossi@kestrel.ai'),
        (103, 'ELIF.NOVAK@QUANTALEDGER.IO'),
    ])

def test_customer_billing_and_support(db):
    check(db, 'customer_billing_and_support', ['customer_id', 'invoiced_cents', 'n_tickets'], ordered=True, expected=[
        (1, 179400, 0),
        (2, 194400, 5),
        (3, 1584000, 9),
        (4, 17400, 2),
        (5, 167400, 1),
        (6, 59400, 6),
        (7, 59400, 0),
        (8, 0, 0),
        (9, 1025000, 5),
        (10, 179400, 1),
        (11, 29400, 0),
        (12, 49500, 0),
        (13, 59400, 2),
        (14, 179400, 2),
        (15, 0, 0),
        (16, 1520000, 4),
        (17, 17400, 3),
        (18, 29700, 0),
        (19, 179400, 3),
        (20, 53400, 2),
        (21, 0, 0),
        (22, 17400, 1),
        (23, 59400, 1),
        (24, 0, 0),
        (25, 179400, 2),
        (26, 4900, 1),
        (27, 17400, 0),
        (28, 17400, 4),
        (29, 179400, 0),
        (30, 0, 3),
        (31, 59400, 3),
        (32, 0, 0),
        (33, 11600, 0),
        (34, 0, 0),
        (35, 0, 0),
        (36, 720000, 2),
    ])
