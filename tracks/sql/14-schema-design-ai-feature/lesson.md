# Schema design for an AI feature

## The prompt
> "We're shipping an AI support assistant inside the customer's product. Design the tables for
> conversations, messages, user feedback (thumbs up/down) and offline eval runs. Then write the
> queries the product and ML teams will run every day."

This is a very common forward-deployed / applied-AI design question. The interviewer is grading
three things: is the model **normalized** (one fact in one place), does the database **refuse bad
data** on its own, and are there **indexes for the actual access patterns**.

## First principles

**Normalize by asking "what is this a fact about?"** The model name is a fact about the
conversation, not about each message, so it lives on `conversations` once. A rating is a fact about
one user's opinion of one message, so `feedback` gets its own table pointing at `messages`.
Duplicating `model` onto every message would let the copies disagree.

```
conversations 1 ──< messages 1 ──< feedback
eval_runs     1 ──< eval_results          (case_id is a stable string from the eval set)
```

**Constraints are the cheapest data-quality system you'll ever own.** Application code has bugs,
backfill scripts skip validation, and the customer's data team will `INSERT` directly. A
constraint is checked on every write, forever:

| Constraint | Stops |
|---|---|
| `NOT NULL` | missing content, a conversation without a model |
| `CHECK (role IN (...))` | typos like `'bot'` or `'Assistant'` |
| `CHECK (rating IN (-1, 1))` | a 0 or a 5-star value sneaking into a thumbs table |
| `REFERENCES t(id)` | orphans: feedback on a message that doesn't exist |
| `UNIQUE (a, b)` | duplicates on a natural key: two messages at seq 2, two votes from one user |
| `ON DELETE CASCADE` | "delete this conversation" (GDPR!) leaving messages and feedback behind |

**Index the access path, not the column.** The hot query is "load conversation 42 in order":
`WHERE conversation_id = ? ORDER BY seq`. An index on `(conversation_id, seq)` answers it with one
seek and no sort, because the index is already in that order. A `UNIQUE (conversation_id, seq)`
constraint creates exactly that index for free. Foreign key columns usually need an index too,
otherwise every cascade delete scans the child table.

```
idx (conversation_id, seq)          WHERE conversation_id = 1 ORDER BY seq
(1,1) (1,2) (1,3) (2,1) (2,2) ...   -> seek to (1, *), read forward: already sorted
```

## Your task (`exercise.sql`)
The tests run the `schema` block as a script on a fresh in-memory db with
`PRAGMA foreign_keys = ON`, load a few rows, and then check your constraints and queries.
Keep the table and column names exactly as given.

### `schema`
- `conversations(id, customer_id, model, created_at)`: `id` is the integer primary key; the other
  three are required.
- `messages(id, conversation_id, seq, role, content, tokens, created_at)`:
  - `conversation_id` must reference an existing conversation; deleting the conversation deletes its
    messages.
  - `seq` is the 1-based position in the conversation (`>= 1`) and is unique within a conversation.
  - `role` is one of `system`, `user`, `assistant`, `tool`.
  - `content` and `created_at` are required; `tokens` is required, defaults to 0, and is never negative.
- `feedback(id, message_id, user_id, rating, comment, created_at)`: `message_id` references
  messages (cascade on delete), `rating` is `-1` or `1`, at most one vote per user per message,
  `comment` is optional, everything else required.
- `eval_runs(id, name, model, started_at)`: `name` is required and unique.
- `eval_results(run_id, case_id, score)`: `run_id` references `eval_runs` (cascade), `score` is
  between 0 and 1 inclusive, and a case appears at most once per run.
- Indexes so that none of these scan a table: the transcript query below (and with no separate sort
  step), `feedback WHERE message_id = ?`, and
  `conversations WHERE customer_id = ? ORDER BY created_at DESC`.

### Queries
1. `transcript` (param `:conversation_id`): columns `seq, role, content`, ordered by `seq`.
2. `thumbs_down_rate_by_model`: columns `model, votes, thumbs_down, pct_down`. `votes` counts all
   feedback rows on that model's messages, `pct_down` is the share of `-1` votes as a percentage
   rounded to 1 decimal. Order by `pct_down` descending, then `model`. Models with no votes don't appear.
3. `eval_regressions` (params `:base_run`, `:new_run`, both eval run **names**): columns
   `case_id, base_score, new_score` for cases present in both runs whose score went down. Order by
   the size of the drop (largest first), then `case_id`.
4. `unanswered_conversations`: conversations whose **last** message (highest `seq`) is from the
   `user`, i.e. the assistant never replied. Columns `conversation_id, customer_id`, ordered by
   `conversation_id`.

## Interview tips
- Start by stating the access patterns out loud ("load a transcript", "rate by model", "compare two
  eval runs"); then justify every index by one of them. Unjustified indexes cost write speed.
- Say why you chose surrogate keys (`id`) plus a unique natural key (`(conversation_id, seq)`):
  stable references for feedback, and duplicates still impossible.
- Mention what you'd do at scale: partition messages by time, move large prompt/response blobs to a
  side table or object storage, soft delete vs hard delete for retention policies.
- Don't forget privacy: conversations contain customer data. Cascading deletes make "forget this
  user" a single statement.

## SQLite vs Postgres
- SQLite enforces foreign keys **only** after `PRAGMA foreign_keys = ON` (per connection). Postgres
  always does.
- SQLite columns are loosely typed: `tokens INTEGER` happily stores `'abc'` unless you add
  `CHECK (typeof(tokens) = 'integer')` or declare the table `STRICT`. Postgres rejects it.
- In Postgres you'd use `BIGINT GENERATED ALWAYS AS IDENTITY`, `timestamptz` for times, an `ENUM`
  or lookup table for `role`, and `jsonb` for tool-call payloads. Postgres does **not** automatically
  index foreign key columns either (only the referenced primary key), so the advice is the same.
- `SUM(rating = -1)` works in SQLite because booleans are integers. In Postgres write
  `COUNT(*) FILTER (WHERE rating = -1)`.

## How this connects
Exercise 13 showed how to read `EXPLAIN QUERY PLAN`; the index tests here use the same check. The
eval tables are the SQL side of the applied-AI track's eval harnesses: once eval results live in a
table, "did the new prompt regress anything?" is one self-join.
