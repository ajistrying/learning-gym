# Joins, anti-joins and the fan-out trap

## A join is "all pairs that satisfy ON"
`customers` (3 rows of it):

| customer_id | name |
|---|---|
| 1 | Northwind Freight |
| 4 | Harbor & Pine |
| 15 | Pollen Market |

`subscriptions` (for those customers):

| subscription_id | customer_id | status |
|---|---|---|
| 1 | 1 | canceled |
| 2 | 1 | active |
| 5 | 4 | canceled |
| 6 | 4 | active |

- `customers c JOIN subscriptions s ON s.customer_id = c.customer_id` (INNER): one row per matching
  pair. Northwind appears **twice**, Pollen Market **not at all**.
- `LEFT JOIN`: every customer at least once; Pollen Market gets `NULL` for every `s.` column.

Each left row produces as many rows as it has matches (with LEFT JOIN, at least one). Always ask "how
many rows per key on each side?" before joining.

## Anti-join: "rows with no match"
```sql
-- 1) LEFT JOIN and keep the unmatched
SELECT c.customer_id FROM customers c
LEFT JOIN subscriptions s ON s.customer_id = c.customer_id
WHERE s.subscription_id IS NULL;          -- test a NOT NULL column of the right table

-- 2) NOT EXISTS (often clearest; never duplicates rows)
SELECT c.customer_id FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM subscriptions s WHERE s.customer_id = c.customer_id);
```
Classic bug: putting a right-table filter in `WHERE` after a `LEFT JOIN`
(`WHERE s.status = 'active'`) turns it back into an inner join, because NULL rows fail the test. Put
such filters in the `ON` clause instead.

## The fan-out trap
Join a parent to **two** one-to-many children and every child row pairs with every other:
Bluebird Clinics has 7 invoices and 5 tickets, so
`customers ⟶ invoices ⟶ support_tickets` yields 7 × 5 = 35 rows for it. `SUM(amount_cents)` is now
5x too big, `COUNT(ticket_id)` 7x. Nothing errors. The numbers are just wrong.

Fix: reduce each child to **one row per key first**, then join:
```sql
SELECT c.customer_id, i.total
FROM customers c
LEFT JOIN (SELECT customer_id, SUM(amount_cents) AS total
           FROM invoices GROUP BY customer_id) i ON i.customer_id = c.customer_id;
```

## Your task (`exercise.sql`)
1. `active_subscription_plans`: `customer, plan, seats` (customer name, plan name, seats) for every
   subscription with status `'active'`, `ORDER BY customer`.
2. `billing_tickets`: `ticket_id, customer, opened_by` for tickets in category `'billing'`, where
   `customer` is the customer name and `opened_by` the opener's email, NULL when the ticket wasn't
   opened by a user. Every billing ticket must appear. `ORDER BY ticket_id`.
3. `customers_without_subscriptions`: `customer_id, name` of customers that have never had a
   subscription, `ORDER BY customer_id`.
4. `users_without_events`: `user_id, email` of users with no rows in `events`, `ORDER BY user_id`.
5. `customer_billing_and_support`: `customer_id, invoiced_cents, n_tickets` for **every** customer:
   total invoice `amount_cents` (any status) and number of support tickets, 0 when there are none.
   `ORDER BY customer_id`. This one is graded on exact numbers, so it catches fan-out.

## Interview tips
- Before writing a join, state the grain: "one row per customer". After writing it, check with
  `COUNT(*)` vs `COUNT(DISTINCT key)`. If they differ, you fanned out.
- `SELECT DISTINCT` to "fix" duplicates is a red flag in a review: it hides a wrong join.
- For "X without Y" questions, reach for `NOT EXISTS`. It reads like the question and is NULL-safe
  (see **04** for why `NOT IN` isn't).

## Dialect notes (SQLite vs Postgres)
- Both support `INNER`, `LEFT`, `CROSS` joins. `RIGHT` and `FULL OUTER JOIN` arrived in SQLite only in
  3.39 (2022); older SQLite needs a swapped LEFT JOIN or a UNION.
- `JOIN ... USING (customer_id)` works in both and merges the key into one column.
- Postgres also has `LATERAL` joins (SQLite doesn't), handy for "top N per group".

## How this connects
Builds on **02**: the pre-aggregated subqueries are just GROUP BY queries used as tables. **04**
covers `EXISTS` / `IN` in depth, and the Analytics module rewrites these subqueries as CTEs (`WITH`).
The fan-out check (`COUNT(*)` vs `COUNT(DISTINCT key)`) is the first thing to run when a customer says
"your dashboard double-counts revenue".
