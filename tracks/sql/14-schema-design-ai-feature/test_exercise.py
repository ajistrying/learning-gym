import re
import sqlite3
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def parse_queries(path):
    """Split a .sql file into {name: sql} on `-- name: <query_name>` lines."""
    queries, name, buf = {}, None, []
    for line in Path(path).read_text().splitlines():
        m = re.match(r"--\s*name:\s*(\w+)", line)
        if m:
            if name:
                queries[name] = "\n".join(buf).strip()
            name, buf = m.group(1), []
        elif name:
            buf.append(line)
    if name:
        queries[name] = "\n".join(buf).strip()
    return queries


Q = parse_queries(HERE / "exercise.sql")


def fresh():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(Q["schema"])
    return db


@pytest.fixture
def db():
    db = fresh()
    db.executescript("""
    INSERT INTO conversations (id, customer_id, model, created_at) VALUES
      (1, 10, 'model-a', '2026-11-01T09:00:00'),
      (2, 10, 'model-b', '2026-11-01T10:00:00'),
      (3, 20, 'model-a', '2026-11-02T09:00:00'),
      (4, 30, 'model-b', '2026-11-03T09:00:00');
    INSERT INTO messages (id, conversation_id, seq, role, content, tokens, created_at) VALUES
      (100, 1, 1, 'system',    'You are helpful.',        5, '2026-11-01T09:00:00'),
      (101, 1, 3, 'assistant', 'Reset it under Settings.', 12, '2026-11-01T09:00:05'),
      (102, 1, 2, 'user',      'How do I reset my key?',   7, '2026-11-01T09:00:01'),
      (103, 2, 1, 'user',      'Export my invoices',       4, '2026-11-01T10:00:00'),
      (104, 2, 2, 'assistant', 'Use Billing > Export.',    6, '2026-11-01T10:00:02'),
      (105, 3, 1, 'user',      'Hello?',                   2, '2026-11-02T09:00:00'),
      (106, 4, 1, 'user',      'SSO is broken',            4, '2026-11-03T09:00:00'),
      (107, 4, 2, 'assistant', 'Which IdP?',               3, '2026-11-03T09:00:01'),
      (108, 4, 3, 'user',      'Okta',                     1, '2026-11-03T09:00:09');
    INSERT INTO feedback (id, message_id, user_id, rating, comment, created_at) VALUES
      (1, 101, 1,  1, NULL,        '2026-11-01T09:01:00'),
      (2, 101, 2, -1, 'too vague', '2026-11-01T09:02:00'),
      (3, 104, 1, -1, NULL,        '2026-11-01T10:01:00'),
      (4, 104, 3, -1, 'wrong menu','2026-11-01T10:03:00'),
      (5, 107, 4,  1, NULL,        '2026-11-03T09:01:00');
    INSERT INTO eval_runs (id, name, model, started_at) VALUES
      (1, 'baseline', 'model-a', '2026-11-04'),
      (2, 'candidate', 'model-b', '2026-11-05');
    INSERT INTO eval_results (run_id, case_id, score) VALUES
      (1, 'refund-policy', 0.9), (1, 'sso-setup', 0.8), (1, 'export', 0.5), (1, 'greeting', 1.0),
      (2, 'refund-policy', 0.6), (2, 'sso-setup', 0.8), (2, 'export', 0.7), (2, 'greeting', 0.9),
      (2, 'new-case', 0.1);
    """)
    return db


def plan(db, sql, params=()):
    return " | ".join(r[-1] for r in db.execute("EXPLAIN QUERY PLAN " + sql, params))


# ---------- constraints: bad data must be rejected ----------

BAD_ROWS = {
    "message for a conversation that doesn't exist":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (999, 1, 'user', 'x', 1, 't')",
    "unknown role":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (3, 2, 'bot', 'x', 1, 't')",
    "duplicate seq in a conversation":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (1, 2, 'user', 'x', 1, 't')",
    "seq must start at 1":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (3, 0, 'user', 'x', 1, 't')",
    "NULL content":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (3, 2, 'user', NULL, 1, 't')",
    "negative tokens":
        "INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (3, 2, 'user', 'x', -5, 't')",
    "conversation without a model":
        "INSERT INTO conversations (customer_id, model, created_at) VALUES (1, NULL, 't')",
    "rating must be -1 or 1":
        "INSERT INTO feedback (message_id, user_id, rating, created_at) VALUES (104, 9, 0, 't')",
    "feedback on a missing message":
        "INSERT INTO feedback (message_id, user_id, rating, created_at) VALUES (999, 9, 1, 't')",
    "same user votes twice on one message":
        "INSERT INTO feedback (message_id, user_id, rating, created_at) VALUES (101, 1, -1, 't')",
    "eval score above 1":
        "INSERT INTO eval_results (run_id, case_id, score) VALUES (1, 'new', 1.5)",
    "eval score below 0":
        "INSERT INTO eval_results (run_id, case_id, score) VALUES (1, 'new', -0.1)",
    "same case twice in one run":
        "INSERT INTO eval_results (run_id, case_id, score) VALUES (1, 'export', 0.4)",
    "result for a missing run":
        "INSERT INTO eval_results (run_id, case_id, score) VALUES (99, 'export', 0.4)",
    "duplicate run name":
        "INSERT INTO eval_runs (name, model, started_at) VALUES ('baseline', 'model-c', 't')",
}


@pytest.mark.parametrize("label", list(BAD_ROWS))
def test_constraint_rejects(db, label):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(BAD_ROWS[label])


def test_good_rows_still_accepted(db):
    db.execute("INSERT INTO messages (conversation_id, seq, role, content, tokens, created_at) VALUES (3, 2, 'tool', '{}', 0, 't')")
    db.execute("INSERT INTO feedback (message_id, user_id, rating, created_at) VALUES (101, 3, -1, 't')")
    db.execute("INSERT INTO eval_results (run_id, case_id, score) VALUES (1, 'edge', 0)")
    db.execute("INSERT INTO eval_results (run_id, case_id, score) VALUES (1, 'edge2', 1)")


def test_deleting_a_conversation_cascades(db):
    db.execute("DELETE FROM conversations WHERE id = 1")
    assert db.execute("SELECT COUNT(*) FROM messages WHERE conversation_id = 1").fetchone() == (0,)
    assert db.execute("SELECT COUNT(*) FROM feedback WHERE message_id IN (100, 101, 102)").fetchone() == (0,)


def test_deleting_an_eval_run_cascades(db):
    db.execute("DELETE FROM eval_runs WHERE name = 'baseline'")
    assert db.execute("SELECT COUNT(*) FROM eval_results WHERE run_id = 1").fetchone() == (0,)


# ---------- indexes for the access patterns ----------

def test_transcript_lookup_uses_an_index(db):
    p = plan(db, Q["transcript"], {"conversation_id": 1})
    assert "USING" in p and "INDEX" in p, p
    assert "TEMP B-TREE" not in p, f"ordering by seq should come from the index, not a sort: {p}"


def test_feedback_by_message_uses_an_index(db):
    p = plan(db, "SELECT rating FROM feedback WHERE message_id = ?", (101,))
    assert "SCAN feedback" not in p and "INDEX" in p, p


def test_conversations_by_customer_uses_an_index(db):
    p = plan(db, "SELECT id FROM conversations WHERE customer_id = ? ORDER BY created_at DESC", (10,))
    assert "SCAN conversations" not in p and "INDEX" in p, p


# ---------- queries ----------

def test_transcript(db):
    rows = db.execute(Q["transcript"], {"conversation_id": 1}).fetchall()
    assert rows == [
        (1, "system", "You are helpful."),
        (2, "user", "How do I reset my key?"),
        (3, "assistant", "Reset it under Settings."),
    ]
    assert db.execute(Q["transcript"], {"conversation_id": 999}).fetchall() == []


def test_thumbs_down_rate_by_model(db):
    rows = db.execute(Q["thumbs_down_rate_by_model"]).fetchall()
    assert rows == [("model-b", 3, 2, 66.7), ("model-a", 2, 1, 50.0)]


def test_eval_regressions(db):
    rows = db.execute(Q["eval_regressions"], {"base_run": "baseline", "new_run": "candidate"}).fetchall()
    assert rows == [("refund-policy", 0.9, 0.6), ("greeting", 1.0, 0.9)]


def test_unanswered_conversations(db):
    assert db.execute(Q["unanswered_conversations"]).fetchall() == [(3, 20), (4, 30)]
