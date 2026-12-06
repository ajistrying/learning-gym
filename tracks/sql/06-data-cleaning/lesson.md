# Data cleaning: normalize, cast, dedupe, UNION

Forward-deployed work starts with a customer's export. Before any metric, you make the data honest:
one spelling per value, real types, explicit NULLs for garbage, and one row per entity.

## The raw import
`raw_signups` came from a CSV, so every column is TEXT:

| signup_id | email | signed_up_at | seats | source |
|---|---|---|---|---|
| 1 | jade.okafor@gmail.com | 2025-03-04 | 3 | ads |
| 2 | JADE.OKAFOR@GMAIL.COM | 2025-03-06 08:12:00 | 3 | Ads |
| 3 | DIEGO.SILVA@… | 03/18/2025 | 25 | sales |
| 5 | info@greenleaf.coop | *(empty)* | n/a | NULL |
| 13 | kofi@lumenpay.africa | 2025-05-10 | -2 | organic |

## Rule 1: normalize keys before comparing or grouping
`lower(trim(email))` makes `' Vik.Zhang@Kestrel.Ai '` and `vik.zhang@kestrel.ai` the same key.

## Rule 2: cast defensively
SQLite is dynamically typed and **CAST never fails**:

| expression | result |
|---|---|
| `CAST('n/a' AS INTEGER)` | `0` (not NULL, not an error!) |
| `CAST('12.0' AS INTEGER)` | `12` |
| `CAST('' AS INTEGER)` | `0` |
| `date('2025-04-01T10:00:00')` | `'2025-04-01'` |
| `date('03/18/2025')` | `NULL` |

So validate the shape first, and map anything you can't trust to NULL on purpose:
```sql
CASE WHEN trim(seats) GLOB '[0-9]*' THEN CAST(trim(seats) AS INTEGER) END   -- else NULL
```
`GLOB` is case-sensitive pattern matching with `*`, `?`, `[0-9]`. NULL means "unknown"; a fake 0 means
"zero seats" and corrupts every average downstream.

## Rule 3: dedupe with an explicit "which row wins"
"One row per email, keep the latest": a row survives if **no other row with the same key is newer**.
```sql
SELECT * FROM users u
WHERE NOT EXISTS (SELECT 1 FROM users newer
                  WHERE <same normalized email>
                    AND <newer is later, ties broken by user_id>);
```
(`ROW_NUMBER() OVER (PARTITION BY key ORDER BY created_at DESC)`, from the Analytics module, does the
same; either is accepted.) Compare timestamps with `datetime(...)` because both `T` and space spellings occur.

## Rule 4: UNION removes duplicates, UNION ALL doesn't
| | keeps duplicates | cost |
|---|---|---|
| `UNION ALL` | yes, just appends | cheap |
| `UNION` | no, removes all duplicate rows (within and across sides) | sort/hash |
| `INTERSECT` / `EXCEPT` | set semantics | sort/hash |

Use `UNION ALL` when you are counting events, `UNION` when you want a set of distinct values.

## Your task (`exercise.sql`)
1. `clean_signups`: one row per `raw_signups` row, `ORDER BY signup_id`, columns
   `signup_id, email, signup_date, seats, source`:
   - `email`: lower-cased and trimmed (NULL stays NULL).
   - `signup_date`: `'YYYY-MM-DD'` text. Accept `YYYY-MM-DD` with or without a time part (`' '` or `'T'`)
     and US `MM/DD/YYYY`; anything else (empty, NULL) becomes NULL.
   - `seats`: an INTEGER when the trimmed text is a positive number (`'12.0'` -> 12, `' 12 '` -> 12),
     otherwise NULL (`'n/a'`, `'ten'`, `''`, `'0'`, `'-2'`, NULL).
   - `source`: lower-cased and trimmed, NULL becomes `'unknown'`.
2. `duplicate_user_emails`: `email, n_rows` for normalized user emails that appear on more than one
   `users` row (ignore NULL emails), `ORDER BY email`.
3. `dedupe_users`: `user_id, email, created_at`: for each normalized non-NULL email, the user row
   with the latest `created_at` (compare as datetimes; if equal, the larger `user_id`). `email` is
   normalized, `created_at` is as stored. `ORDER BY email`.
4. `signups_already_users`: `email`: normalized signup emails that also belong to some user
   (normalized), each once, `ORDER BY email`.
5. `contact_email_counts`: one row `n_union_all, n_union`: the number of rows when you combine the
   normalized non-NULL emails of `users` and `raw_signups` with `UNION ALL`, and with `UNION`.

## Interview tips
- Profile first: `SELECT col, COUNT(*) FROM t GROUP BY col ORDER BY 2 DESC` shows the mess in seconds.
- State each cleaning rule and its edge cases before writing SQL ("is '0' seats valid?"). In a real
  engagement, write them down and confirm with the customer.
- Dedupe needs a winner rule *and* a tie-breaker. Without one, reruns can keep different rows.
- Clean into a new table or view; keep the raw data so you can re-run with better rules.

## Dialect notes (SQLite vs Postgres)
- Postgres `CAST('n/a' AS integer)` raises an error. Good for safety, bad mid-pipeline. Validate with a regex
  (`seats ~ '^\s*\d+(\.0+)?\s*$'`) first. Postgres 16+ has `pg_input_is_valid('n/a', 'integer')`.
- Postgres parses dates with `to_date(s, 'MM/DD/YYYY')`; SQLite has no format-driven parser, hence substr.
- Pattern matching: SQLite `GLOB` (case-sensitive) and `LIKE` (case-insensitive for ASCII);
  Postgres `LIKE` is case-sensitive, `ILIKE` isn't, `~` is regex.
- Postgres `DISTINCT ON (lower(email)) ... ORDER BY lower(email), created_at DESC` is a one-line dedupe.

## How this connects
Uses everything so far: `lower/trim` and `CASE` from **05**, correlated `NOT EXISTS` from **04**,
`GROUP BY ... HAVING` from **02**. **07** turns a dedupe like this into actual writes (UPDATE/DELETE inside
a transaction). In the applied-AI work, this is what you do before handing customer records to a model:
duplicates and fake zeros become confident wrong answers.
