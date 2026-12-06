"""Grades exercise.sql: each named block is run as a script on a fresh copy of seed.sql, then the tables are checked."""
import re
import sqlite3
from pathlib import Path

import pytest

HERE = Path(__file__).parent
NOW = "2025-07-01 00:00:00"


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


def fresh_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript((HERE / "seed.sql").read_text())
    return conn


def run(conn, name):
    assert name in QUERIES, f"exercise.sql has no `-- name: {name}` block"
    conn.executescript(QUERIES[name])
    return conn


def flags(conn):
    return {(c, f): (v, u) for c, f, v, u in conn.execute("SELECT * FROM account_flags")}


def test_enable_beta_reports():
    before = flags(fresh_db())
    after = flags(run(fresh_db(), "enable_beta_reports"))
    for cid in (3, 7, 12):
        assert after.get((cid, "beta_reports")) == ("on", NOW), f"customer {cid} should have beta_reports=on at {NOW}"
    assert len(after) == len(before) + 2, "customer 3 already had the flag: update it, don't add a second row"
    untouched = {k: v for k, v in before.items() if k not in {(3, "beta_reports")}}
    assert all(after[k] == v for k, v in untouched.items()), "other flags must not change"


def test_enable_beta_reports_is_idempotent():
    conn = run(fresh_db(), "enable_beta_reports")
    once = flags(conn)
    assert flags(run(conn, "enable_beta_reports")) == once, "running the upsert twice must give the same table"


def test_flag_at_risk_customers():
    conn = fresh_db()
    conn.execute("INSERT INTO account_flags VALUES (3, 'at_risk', 'no', '2025-01-01 00:00:00')")
    after = flags(run(conn, "flag_at_risk_customers"))
    at_risk = sorted(c for (c, f), (v, u) in after.items() if f == "at_risk")
    assert at_risk == [2, 3, 6, 9, 16, 28], f"at_risk customers are {at_risk}"
    assert all(after[(c, "at_risk")] == ("yes", NOW) for c in at_risk), f"every at_risk row should be ('yes', '{NOW}')"
    assert len(after) == 12 + 6, "expected 12 seed flags + 5 new rows + 1 updated (customer 3 already had at_risk)"


def subs(conn):
    return {sid: mrr for sid, mrr in conn.execute("SELECT subscription_id, mrr_cents FROM subscriptions")}


def test_sync_list_prices():
    before = subs(fresh_db())
    after = subs(run(fresh_db(), "sync_list_prices"))
    assert after[7] == 29900 and after[23] == 9900, "discounted active subscriptions move to list price"
    for sid in (4, 11, 19, 36):
        assert after[sid] == before[sid] and after[sid] is not None, \
            f"subscription {sid} is on Enterprise (custom price, NULL list price): its mrr must not change"
    assert after[1] == before[1] == 9900, "canceled subscriptions keep their historical price"
    assert after[32] is None, "trialing subscriptions stay NULL"
    changed = {k for k in before if before[k] != after[k]}
    assert changed == {7, 23}, f"only subscriptions 7 and 23 should change, changed: {sorted(changed)}"


def test_purge_orphan_events():
    conn = run(fresh_db(), "purge_orphan_events")
    n, orphans = conn.execute(
        "SELECT COUNT(*), SUM(user_id IS NULL OR user_id NOT IN (SELECT user_id FROM users)) FROM events").fetchone()
    assert orphans == 0, "anonymous (NULL) and deleted-user events should be gone"
    assert n == 300 - 11 - 8, f"{n} events left; only the 19 orphans should be deleted"


def seats(conn):
    return dict(conn.execute("SELECT subscription_id, seats FROM subscriptions WHERE subscription_id IN (2, 3)"))


def test_move_seats():
    assert re.search(r"\bBEGIN\b", QUERIES.get("move_seats", ""), re.I) and \
        re.search(r"\b(COMMIT|END)\b", QUERIES["move_seats"], re.I), "wrap the two updates in BEGIN ... COMMIT"
    assert seats(run(fresh_db(), "move_seats")) == {2: 65, 3: 80}


def test_move_seats_is_all_or_nothing():
    conn = fresh_db()
    conn.execute("UPDATE subscriptions SET seats = 3 WHERE subscription_id = 3")  # can't give away 5
    conn.commit()
    with pytest.raises(sqlite3.IntegrityError):
        run(conn, "move_seats")
    if conn.in_transaction:
        conn.rollback()  # what any client does when a statement in a transaction fails
    assert seats(conn) == {2: 60, 3: 3}, "a failed transfer must leave both subscriptions unchanged"
