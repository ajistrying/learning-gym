-- Schema design for an AI assistant feature. See lesson.md for the full spec.
-- The `schema` block runs as one script (PRAGMA foreign_keys = ON is set by the tests).
-- The columns are given; add the keys, constraints and indexes the spec asks for.

-- name: schema
CREATE TABLE conversations (
  id          INTEGER PRIMARY KEY,
  customer_id INTEGER,
  model       TEXT,
  created_at  TEXT
);

CREATE TABLE messages (
  id              INTEGER PRIMARY KEY,
  conversation_id INTEGER,
  seq             INTEGER,
  role            TEXT,
  content         TEXT,
  tokens          INTEGER,
  created_at      TEXT
);

CREATE TABLE feedback (
  id         INTEGER PRIMARY KEY,
  message_id INTEGER,
  user_id    INTEGER,
  rating     INTEGER,
  comment    TEXT,
  created_at TEXT
);

CREATE TABLE eval_runs (
  id         INTEGER PRIMARY KEY,
  name       TEXT,
  model      TEXT,
  started_at TEXT
);

CREATE TABLE eval_results (
  run_id  INTEGER,
  case_id TEXT,
  score   REAL
);

-- name: transcript
-- params: :conversation_id
-- columns: seq, role, content
SELECT NULL WHERE 0;

-- name: thumbs_down_rate_by_model
-- columns: model, votes, thumbs_down, pct_down
SELECT NULL WHERE 0;

-- name: eval_regressions
-- params: :base_run, :new_run (eval_runs.name)
-- columns: case_id, base_score, new_score
SELECT NULL WHERE 0;

-- name: unanswered_conversations
-- columns: conversation_id, customer_id
SELECT NULL WHERE 0;
