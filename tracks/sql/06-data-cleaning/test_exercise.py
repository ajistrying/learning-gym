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


def test_clean_signups(db):
    check(db, 'clean_signups', ['signup_id', 'email', 'signup_date', 'seats', 'source'], ordered=True, expected=[
        (1, 'jade.okafor@gmail.com', '2025-03-04', 3, 'ads'),
        (2, 'jade.okafor@gmail.com', '2025-03-06', 3, 'ads'),
        (3, 'diego.silva@northwindfreight.com', '2025-03-18', 25, 'sales'),
        (4, 'tomas@brightforge.io', '2025-04-01', 12, 'referral'),
        (5, 'info@greenleaf.coop', None, None, 'unknown'),
        (6, None, '2025-04-03', None, 'ads'),
        (7, 'rosa.diaz@sunpeak.com', '2025-04-09', 8, 'organic'),
        (8, 'wei@quillstack.dev', '2025-04-12', 12, 'organic'),
        (9, 'wei.rossi@bluebirdclinics.com', '2025-04-20', 5, 'referral'),
        (10, 'hello@fernway.travel', None, None, 'ads'),
        (11, 'ops@marlinports.com', '2025-05-02', 40, 'sales'),
        (12, 'ops@marlinports.com', '2025-05-03', 40, 'sales'),
        (13, 'kofi@lumenpay.africa', '2025-05-10', None, 'organic'),
        (14, 'nora.kim@harbourline.ca', '2025-05-21', 6, 'referral'),
        (15, 'uma@petalbox.shop', '2025-05-28', 1, 'unknown'),
        (16, 'ben.costa@kestrel.ai', '2025-06-01', 15, 'webinar'),
        (17, 'dev@oxbowdata.com', '2025-06-05', 20, 'webinar'),
        (18, 'ivan@kitepoint.io', '2025-06-14', None, 'ads'),
        (19, 'sales@copperline.net', '2025-06-20', 9, 'sales'),
        (20, 'lena.fischer@rhinestat.de', '2025-06-25', 7, 'organic'),
    ])

def test_duplicate_user_emails(db):
    check(db, 'duplicate_user_emails', ['email', 'n_rows'], ordered=True, expected=[
        ('ana.novak@northwindfreight.com', 2),
        ('elif.novak@quantaledger.io', 2),
        ('rosa.diaz@bluebirdclinics.com', 2),
        ('rosa.rossi@kestrel.ai', 3),
        ('vik.zhang@kestrel.ai', 2),
    ])

def test_dedupe_users(db):
    check(db, 'dedupe_users', ['user_id', 'email', 'created_at'], ordered=True, expected=[
        (82, 'ana.iyer@embercoffee.com', '2024-11-06 18:19:00'),
        (65, 'ana.kaya@juniperhotels.com', '2024-01-10 01:32:00'),
        (66, 'ana.mensah@juniperhotels.com', '2024-05-27 22:40:00'),
        (98, 'ana.novak@northwindfreight.com', '2025-03-02 10:00:00'),
        (85, 'ana.okafor@oakmontdental.com', '2025-06-28 12:00:00'),
        (13, 'ben.costa@kestrel.ai', '2023-03-17 16:51:00'),
        (61, 'ben.haddad@nimbusgames.gg', '2024-02-17T21:58:00'),
        (33, 'ben.kim@ferrosteel.de', '2024-08-12T17:05:00'),
        (41, 'ben.reyes@copperline.net', '2023-09-22T21:23:00'),
        (37, 'ben.shah@mosaichealth.org', '2024-10-29 17:11:00'),
        (71, 'ben.silva@pebblepay.io', '2024-05-08T21:49:00'),
        (97, 'chloe.reyes@zephyrair.com', '2025-04-08 17:34:00'),
        (26, 'diego.horvat@brightpath.edu', '2023-11-12T15:37:00'),
        (87, 'diego.kaya@riverbendlog.com', '2024-08-27 17:30:00'),
        (47, 'diego.kim@graniteins.com', '2024-12-17T22:09:00'),
        (31, 'diego.larsen@ferrosteel.de', '2024-07-06T18:16:00'),
        (84, 'diego.moreau@polarisgrid.com', '2025-04-01 20:10:00'),
        (88, 'diego.okafor@starlingmedia.tv', '2024-10-27 17:20:00'),
        (1, 'diego.silva@northwindfreight.com', '2023-09-25 21:03:00'),
        (30, 'elif.kim@ferrosteel.de', '2024-01-24 17:49:00'),
        (103, 'elif.novak@quantaledger.io', '2025-06-01 12:00:00'),
        (86, 'elif.patel@oakmontdental.com', '2025-05-14 20:05:00'),
        (60, 'elif.sato@nimbusgames.gg', '2024-05-11 13:58:00'),
        (59, 'farah.byrne@nimbusgames.gg', '2023-12-05 13:59:00'),
        (17, 'farah.kim@harborpine.co', '2023-04-06T08:37:00'),
        (78, 'farah.novak@wrenlegal.com', '2025-01-03T23:16:00'),
        (40, 'farah.patel@copperline.net', '2024-05-08 03:28:00'),
        (92, 'farah.rossi@fathom.dev', '2024-10-22 16:35:00'),
        (56, 'gus.horvat@vireobio.com', '2023-12-30T14:41:00'),
        (77, 'hana.okafor@sprocketworks.io', '2024-07-05 19:48:00'),
        (43, 'hana.silva@orbitcouriers.com', '2023-10-17 11:55:00'),
        (51, 'ivan.diaz@pollenmarket.com', '2023-12-24 19:46:00'),
        (72, 'ivan.fischer@summitschools.org', '2024-11-21 13:23:00'),
        (53, 'ivan.okafor@vireobio.com', '2024-09-18 14:02:00'),
        (23, 'ivan.patel@saguarosolar.com', '2023-08-03 12:45:00'),
        (58, 'ivan.sato@atlasmovers.co', '2023-12-03 22:41:00'),
        (29, 'ivan.zhang@ferrosteel.de', '2023-08-04T11:33:00'),
        (18, 'jade.haddad@harborpine.co', '2024-04-27T17:46:00'),
        (95, 'jade.mensah@zephyrair.com', '2025-06-28 12:00:00'),
        (25, 'jade.petrov@brightpath.edu', '2024-09-02T21:06:00'),
        (83, 'kofi.haddad@polarisgrid.com', '2025-03-17 21:17:00'),
        (75, 'kofi.iyer@sprocketworks.io', '2025-03-20 19:12:00'),
        (91, 'kofi.mensah@fathom.dev', '2024-07-24T19:25:00'),
        (3, 'kofi.patel@northwindfreight.com', '2024-04-15 23:05:00'),
        (48, 'kofi.silva@graniteins.com', '2024-01-24 14:13:00'),
        (64, 'mateo.costa@redwoodcu.org', '2024-11-24 21:45:00'),
        (16, 'mateo.fischer@harborpine.co', '2023-12-19 12:15:00'),
        (21, 'mateo.horvat@saguarosolar.com', '2024-03-29 12:45:00'),
        (52, 'mateo.kaya@vireobio.com', '2024-11-05T19:41:00'),
        (4, 'nora.diaz@bluebirdclinics.com', '2023-12-25T16:35:00'),
        (89, 'nora.horvat@fathom.dev', '2025-06-20 15:15:00'),
        (11, 'nora.mensah@kestrel.ai', '2023-09-11T12:04:00'),
        (46, 'nora.nasser@latticelabs.dev', '2024-11-22 10:16:00'),
        (74, 'nora.petrov@meridianfw.com', '2024-08-09 19:12:00'),
        (8, 'omar.byrne@bluebirdclinics.com', '2024-05-02 15:09:00'),
        (19, 'omar.fischer@harborpine.co', '2024-06-21 08:17:00'),
        (15, 'omar.moreau@kestrel.ai', '2023-03-05T18:41:00'),
        (32, 'omar.petrov@ferrosteel.de', '2024-10-18 13:44:00'),
        (27, 'omar.reyes@brightpath.edu', '2024-05-16 20:46:00'),
        (69, 'omar.rossi@cobaltmining.com', '2024-09-14 23:15:00'),
        (57, 'omar.shah@vireobio.com', '2024-12-17 17:17:00'),
        (80, 'paula.kaya@embercoffee.com', '2024-11-12T19:18:00'),
        (45, 'rosa.costa@orbitcouriers.com', '2024-02-06 10:15:00'),
        (99, 'rosa.diaz@bluebirdclinics.com', '2025-01-15 09:30:00'),
        (50, 'rosa.iyer@graniteins.com', '2024-12-29T20:49:00'),
        (96, 'rosa.kim@zephyrair.com', '2025-04-28T18:15:00'),
        (102, 'rosa.rossi@kestrel.ai', '2025-05-20 08:00:00'),
        (93, 'sam.fischer@cascadewater.org', '2024-11-21 17:25:00'),
        (42, 'sam.nasser@copperline.net', '2023-11-05T18:59:00'),
        (67, 'sam.patel@cobaltmining.com', '2024-10-02 00:19:00'),
        (79, 'tomas.iyer@wrenlegal.com', '2024-07-22 21:32:00'),
        (24, 'tomas.larsen@tidewaterfoods.com', '2024-08-18 10:28:00'),
        (68, 'tomas.moreau@cobaltmining.com', '2024-10-23T00:24:00'),
        (63, 'tomas.okafor@redwoodcu.org', '2024-07-01 00:24:00'),
        (28, 'uma.moreau@ferrosteel.de', '2024-02-20T20:30:00'),
        (39, 'uma.novak@copperline.net', '2024-11-03 02:51:00'),
        (94, 'vik.fischer@zephyrair.com', '2025-01-28 16:09:00'),
        (10, 'vik.horvat@kestrel.ai', '2023-04-25 11:25:00'),
        (62, 'vik.kim@redwoodcu.org', '2025-01-11 21:52:00'),
        (38, 'vik.mensah@mosaichealth.org', '2023-10-14 17:13:00'),
        (54, 'vik.nasser@vireobio.com', '2024-05-15 14:31:00'),
        (49, 'vik.rossi@graniteins.com', '2024-02-06T13:04:00'),
        (100, 'vik.zhang@kestrel.ai', '2025-04-10T14:00:00'),
        (55, 'wei.iyer@vireobio.com', '2024-07-09 18:23:00'),
        (70, 'wei.petrov@pebblepay.io', '2025-04-16T22:42:00'),
        (6, 'wei.rossi@bluebirdclinics.com', '2023-06-16 15:49:00'),
        (7, 'wei.sato@bluebirdclinics.com', '2023-07-13 10:24:00'),
        (90, 'wei.zhang@fathom.dev', '2025-06-28 12:00:00'),
        (12, 'yara.fischer@kestrel.ai', '2024-02-04 11:41:00'),
        (22, 'yara.horvat@saguarosolar.com', '2023-09-16T21:07:00'),
        (34, 'yara.iyer@mosaichealth.org', '2024-06-04 22:28:00'),
        (73, 'yara.kim@meridianfw.com', '2024-06-19T14:41:00'),
        (36, 'yara.nasser@mosaichealth.org', '2024-01-06 18:56:00'),
        (44, 'yara.novak@orbitcouriers.com', '2023-11-19T16:34:00'),
        (35, 'zoe.costa@mosaichealth.org', '2024-09-20 23:05:00'),
        (81, 'zoe.mensah@embercoffee.com', '2025-06-28 12:00:00'),
        (76, 'zoe.silva@sprocketworks.io', '2025-04-11 16:48:00'),
    ])

def test_signups_already_users(db):
    check(db, 'signups_already_users', ['email'], ordered=True, expected=[
        ('ben.costa@kestrel.ai',),
        ('diego.silva@northwindfreight.com',),
        ('wei.rossi@bluebirdclinics.com',),
    ])

def test_contact_email_counts(db):
    check(db, 'contact_email_counts', ['n_union_all', 'n_union'], ordered=False, expected=[
        (122, 111),
    ])
