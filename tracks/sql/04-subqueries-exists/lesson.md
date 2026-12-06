# Subqueries, EXISTS and IN

## Three places a subquery can go
```sql
-- 1. As a value (scalar subquery: must return one row, one column)
SELECT invoice_id FROM invoices
WHERE amount_cents > (SELECT AVG(amount_cents) FROM invoices);

-- 2. As a list
SELECT name FROM customers
WHERE customer_id IN (SELECT customer_id FROM subscriptions WHERE status = 'past_due');

-- 3. As an existence test
SELECT name FROM customers c
WHERE EXISTS (SELECT 1 FROM invoices i WHERE i.customer_id = c.customer_id AND i.status = 'open');
```
Number 3 is **correlated**: the inner query refers to `c`, the current outer row, so conceptually it
runs once per customer. (The optimizer usually turns it into a join; correlated is not automatically slow.)
`EXISTS` only cares whether a row exists, so `SELECT 1` is the convention.

## The NOT IN / NULL trap
`support_tickets.opened_by_user_id` (some tickets came in by phone):

| ticket_id | opened_by_user_id |
|---|---|
| 1 | NULL |
| 2 | 7 |

`user_id NOT IN (NULL, 7, ...)` expands to `user_id <> NULL AND user_id <> 7 AND ...`. The first part is UNKNOWN
for every user, so the condition is never TRUE and the query returns **zero rows**, with no error. `NOT EXISTS` doesn't have this problem:
```sql
WHERE NOT EXISTS (SELECT 1 FROM support_tickets t WHERE t.opened_by_user_id = u.user_id)
```
(`IN` is fine with NULLs in the list; only the negation breaks.)

## Greatest-per-group with a correlated subquery
"Each customer's most recent subscription":
```sql
SELECT ... FROM subscriptions s
WHERE s.started_at = (SELECT MAX(s2.started_at) FROM subscriptions s2
                      WHERE s2.customer_id = s.customer_id);
```
Same table, two aliases. Read it as "keep the row whose date is the max among its siblings".

## Your task (`exercise.sql`)
1. `above_average_invoices`: `invoice_id, customer_id, amount_cents` of invoices whose amount is above
   the average invoice amount, `ORDER BY amount_cents DESC, invoice_id`.
2. `customers_with_open_invoices`: `customer_id, name` of customers with at least one invoice in
   status `'open'`, `ORDER BY customer_id`. One row per customer.
3. `users_who_never_opened_a_ticket`: `user_id` of users who never opened a support ticket,
   `ORDER BY user_id`.
4. `latest_subscription`: `customer_id, subscription_id, plan_id, status` of each customer's most
   recent subscription (largest `started_at`), `ORDER BY customer_id`. Customers with no subscriptions
   don't appear.
5. `german_customer_ticket_counts`: `name, n_tickets` for customers with `country = 'DE'`, where
   `n_tickets` is their number of tickets (0 if none), `ORDER BY name`. Use a scalar subquery.
6. `customers_on_enterprise_plans`: `customer_id, name` of customers that have (or had) a subscription
   to the plan named `'Enterprise'`, `ORDER BY customer_id`. Look the plan up by name, don't hard-code its id.

## Interview tips
- `IN` vs `EXISTS` vs `JOIN` for semi-joins: all return the same rows when written correctly, but
  `JOIN` can duplicate the outer row (fan-out, **03**). Say this.
- If you ever write `NOT IN (SELECT ...)`, either guarantee the column is `NOT NULL` or add
  `WHERE col IS NOT NULL` to the subquery, and say why.
- A scalar subquery that returns 2 rows is an error in Postgres; SQLite silently uses the first row.

## Dialect notes (SQLite vs Postgres)
- SQLite: a scalar subquery returning several rows uses the first one; Postgres errors
  ("more than one row returned by a subquery").
- Postgres has `= ANY (SELECT ...)`, `> ALL (SELECT ...)` and `DISTINCT ON (customer_id)`, a neat
  greatest-per-group shortcut that SQLite lacks.
- Row-value comparisons `(a, b) IN (SELECT x, y ...)` work in both (SQLite 3.15+).

## How this connects
The anti-join from **03**, now NULL-proof. The scalar subquery in `SELECT` is the per-row alternative
to the pre-aggregated join from **03**. **06** uses a correlated `NOT EXISTS` to dedupe rows, and the
Analytics module replaces greatest-per-group subqueries with `ROW_NUMBER()` and nested subqueries with
CTEs.
