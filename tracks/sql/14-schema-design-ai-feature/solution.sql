-- name: schema
CREATE TABLE conversations (
  id          INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL,
  model       TEXT    NOT NULL,
  created_at  TEXT    NOT NULL
);

CREATE TABLE messages (
  id              INTEGER PRIMARY KEY,
  conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  seq             INTEGER NOT NULL CHECK (seq >= 1),
  role            TEXT    NOT NULL CHECK (role IN ('system', 'user', 'assistant', 'tool')),
  content         TEXT    NOT NULL,
  tokens          INTEGER NOT NULL DEFAULT 0 CHECK (tokens >= 0),
  created_at      TEXT    NOT NULL,
  UNIQUE (conversation_id, seq)          -- also the index for "load a transcript in order"
);

CREATE TABLE feedback (
  id         INTEGER PRIMARY KEY,
  message_id INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
  user_id    INTEGER NOT NULL,
  rating     INTEGER NOT NULL CHECK (rating IN (-1, 1)),
  comment    TEXT,
  created_at TEXT    NOT NULL,
  UNIQUE (message_id, user_id)           -- one vote per user per message; also indexes FK lookups
);

CREATE TABLE eval_runs (
  id         INTEGER PRIMARY KEY,
  name       TEXT NOT NULL UNIQUE,
  model      TEXT NOT NULL,
  started_at TEXT NOT NULL
);

CREATE TABLE eval_results (
  run_id  INTEGER NOT NULL REFERENCES eval_runs(id) ON DELETE CASCADE,
  case_id TEXT    NOT NULL,
  score   REAL    NOT NULL CHECK (score BETWEEN 0 AND 1),
  PRIMARY KEY (run_id, case_id)
);

CREATE INDEX idx_conversations_customer ON conversations (customer_id, created_at);

-- name: transcript
SELECT seq, role, content
FROM messages
WHERE conversation_id = :conversation_id
ORDER BY seq;

-- name: thumbs_down_rate_by_model
SELECT c.model,
       COUNT(*)                                     AS votes,
       SUM(f.rating = -1)                           AS thumbs_down,
       ROUND(100.0 * SUM(f.rating = -1) / COUNT(*), 1) AS pct_down
FROM feedback f
JOIN messages m      ON m.id = f.message_id
JOIN conversations c ON c.id = m.conversation_id
GROUP BY c.model
ORDER BY pct_down DESC, c.model;

-- name: eval_regressions
SELECT b.case_id,
       b.score AS base_score,
       n.score AS new_score
FROM eval_results b
JOIN eval_results n ON n.case_id = b.case_id
WHERE b.run_id = (SELECT id FROM eval_runs WHERE name = :base_run)
  AND n.run_id = (SELECT id FROM eval_runs WHERE name = :new_run)
  AND n.score < b.score
ORDER BY b.score - n.score DESC, b.case_id;

-- name: unanswered_conversations
SELECT c.id AS conversation_id, c.customer_id
FROM conversations c
JOIN messages last ON last.conversation_id = c.id
WHERE last.seq = (SELECT MAX(seq) FROM messages WHERE conversation_id = c.id)
  AND last.role = 'user'
ORDER BY c.id;
