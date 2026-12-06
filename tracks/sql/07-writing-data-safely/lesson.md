# Writing data safely: upsert, UPDATE, DELETE, transactions

Reading the wrong rows gives a wrong number. Writing the wrong rows loses customer data. The habits:
**select before you write**, **make writes idempotent**, and **group related writes in a transaction**.

## Upsert: insert, or update if it already exists
`account_flags` has `PRIMARY KEY (customer_id, flag)`:

| customer_id | flag | value | updated_at |
|---|---|---|---|
| 3 | beta_reports | off | 2025-02-01 09:00:00 |

```sql
INSERT INTO account_flags (customer_id, flag, value, updated_at)
VALUES (3, 'beta_reports', 'on', '2025-07-01 00:00:00')
ON CONFLICT (customer_id, flag) DO UPDATE
  SET value = excluded.value, updated_at = excluded.updated_at;
```
`excluded` is the row that failed to insert. Run it twice and you get the same table: it's
**idempotent**, so a retried job is harmless. `DO NOTHING` keeps the existing row instead.
(`INSERT OR REPLACE` looks similar but *deletes* the old row first: other columns reset and
`ON DELETE` cascades fire. Prefer `ON CONFLICT`.)

`INSERT` can take a `SELECT` instead of `VALUES`. One SQLite quirk: in `INSERT ... SELECT ... FROM t
ON CONFLICT ...`, the parser would read `ON` as a join condition, so the SELECT needs a `WHERE` (even
`WHERE true`) or a `GROUP BY` before `ON CONFLICT`.

## UPDATE with a subquery
```sql
UPDATE subscriptions
SET mrr_cents = (SELECT p.monthly_price_cents FROM plans p WHERE p.plan_id = subscriptions.plan_id)
WHERE status = 'active';
```
The subquery is evaluated per row being updated. Danger: if the subquery finds NULL (Enterprise has
no list price), the row is overwritten with NULL. Restrict the `WHERE` so you only touch rows you mean
to. Run the same `WHERE` as a `SELECT` first and look at the count.

## DELETE
`DELETE FROM t WHERE ...` with no WHERE empties the table. Same habit: `SELECT COUNT(*)` with the
identical WHERE, check the number, then delete. `NOT EXISTS` finds orphans (rows whose parent is gone).

## Transactions: all or nothing
By default every statement commits on its own (autocommit). To make several statements one unit:
```sql
BEGIN;
UPDATE subscriptions SET seats = seats + 5 WHERE subscription_id = 2;
UPDATE subscriptions SET seats = seats - 5 WHERE subscription_id = 3;   -- may fail the CHECK
COMMIT;
```
If any statement fails, the client issues `ROLLBACK` and **both** updates disappear. Without `BEGIN`,
the first update would already be committed: seats created from nothing.

## Your task (`exercise.sql`)
Each block is run as a script on a fresh copy of the seed, then the tests inspect the tables. Use the
fixed timestamp `'2025-07-01 00:00:00'` wherever a "now" is needed.
1. `enable_beta_reports`: set flag `beta_reports` to `'on'` (updated_at = the fixed timestamp) for
   customers 3, 7 and 12, in one statement. Customer 3 already has the flag (`'off'`); 7 and 12 don't.
   Must be safe to run twice.
2. `flag_at_risk_customers`: in one `INSERT ... SELECT`, upsert flag `at_risk` = `'yes'` (fixed
   timestamp) for every customer with **4 or more** support tickets. Existing `at_risk` rows are updated.
3. `sync_list_prices`: for **active** subscriptions, set `mrr_cents` to the plan's
   `monthly_price_cents`. Plans with no list price (NULL, custom pricing) keep their current `mrr_cents`.
   Canceled, trialing and past-due subscriptions are untouched.
4. `purge_orphan_events`: delete events with a NULL `user_id` or whose `user_id` has no row in `users`.
5. `move_seats`: Bluebird Clinics merged a team into Northwind Freight. In one transaction
   (`BEGIN ... COMMIT`), add 5 seats to subscription 2 and remove 5 from subscription 3. If the
   removal would break `CHECK (seats >= 0)`, neither change may persist (the test sets up that case
   and rolls back after the error, as a client would).

## Interview tips
- Say "I'll run this as a SELECT first" before any UPDATE/DELETE. It's what seniors do on prod.
- Mention idempotency for anything a job or webhook runs: upserts and "set to X" beat "add 1".
- Know the failure mode: a transaction protects atomicity, not logic. A wrong WHERE commits just fine.
- `RETURNING` (SQLite 3.35+, Postgres) shows exactly which rows a write changed; great for audit logs.

## Dialect notes (SQLite vs Postgres)
- `ON CONFLICT ... DO UPDATE` with `excluded` is the same syntax in both (SQLite borrowed it from
  Postgres). MySQL uses `ON DUPLICATE KEY UPDATE`. The standard (and Postgres 15+) has `MERGE`.
- Postgres needs no `WHERE true` trick for `INSERT ... SELECT ... ON CONFLICT`.
- `UPDATE ... FROM other_table` exists in both (SQLite 3.33+), an alternative to the correlated subquery.
- In Postgres, an error inside a transaction aborts it: every later statement fails until `ROLLBACK`.
  SQLite rolls back only the failing statement and leaves the transaction open; your client decides.

## How this connects
The `WHERE` clauses are **01**-**04** again, now with consequences: the NULL list price is the NULL
trap from **01**, orphan detection is the anti-join from **03**/**04**, and "4+ tickets" is **02**'s HAVING.
**06**'s dedupe becomes a real cleanup when combined with DELETE in a transaction. Compare the Python
track's key-value store with transactions (**python/22**): `BEGIN`/`ROLLBACK` there is an undo log you built
by hand.
