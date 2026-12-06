# Aggregates, GROUP BY and HAVING

## From rows to groups
`GROUP BY` collapses rows that share a key into one output row. Every selected column must be either
part of the key or wrapped in an aggregate (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`).

A 3-row example shaped like `users`:

| user_id | customer_id | email | role |
|---|---|---|---|
| 9 | 3 | vik.zhang@kestrel.ai | admin |
| 10 | 3 | vik.horvat@kestrel.ai | NULL |
| 104 | 3 | NULL | NULL |

```sql
SELECT customer_id, COUNT(*), COUNT(email), COUNT(role), COUNT(DISTINCT role)
FROM users GROUP BY customer_id;
-- 3 | 3 | 2 | 1 | 1
```
- `COUNT(*)` counts **rows**.
- `COUNT(col)` counts rows where col is **not NULL**.
- `COUNT(DISTINCT col)` counts distinct non-NULL values.
- `SUM`, `AVG`, `MIN`, `MAX` also skip NULLs. `SUM` of zero rows (or only NULLs) is NULL, not 0.
- `GROUP BY method` puts all NULL methods into **one** group (unlike `=`, grouping treats NULLs as equal).

## WHERE vs HAVING
```sql
SELECT customer_id, COUNT(*) AS n
FROM support_tickets
WHERE category = 'bug'        -- filters ROWS, before grouping
GROUP BY customer_id
HAVING COUNT(*) >= 2;         -- filters GROUPS, after grouping
```
You can't use an aggregate in `WHERE`: the groups don't exist yet.

## No GROUP BY = one group
`SELECT COUNT(*), AVG(csat) FROM support_tickets` aggregates the whole table into exactly one row
(even if the table is empty).

## Your task (`exercise.sql`)
1. `users_per_customer`: `customer_id, n_users, n_with_email, n_with_role` (rows, rows with an email,
   rows with a role) for every customer that has users, `ORDER BY customer_id`.
2. `payments_by_method`: `method, n_payments, net_cents` where `net_cents` is the sum of `amount_cents`
   (refunds are negative and must net out). NULL method is its own row. `ORDER BY method`.
3. `plan_history`: `customer_id, n_subscriptions, n_distinct_plans` for customers with **more than one**
   subscription, `ORDER BY customer_id`. (A customer who churned and came back on the same plan has
   2 subscriptions but 1 distinct plan.)
4. `busy_customers`: `customer_id, n_tickets` for customers with at least 4 tickets,
   `ORDER BY n_tickets DESC, customer_id`.
5. `csat_summary`: one row `n_tickets, n_rated, avg_csat, avg_csat_if_null_were_zero`. The two averages
   are rounded to 2 decimals; the second treats unrated tickets as 0 (to show why you shouldn't).
6. `invoice_status_totals`: `status, n_invoices, n_customers, total_cents` (`n_customers` = distinct
   customers with an invoice in that status), `ORDER BY total_cents DESC`.

## Interview tips
- When asked "how many X", ask: rows or distinct entities? Including NULLs? This is the
  `COUNT(*)` / `COUNT(col)` / `COUNT(DISTINCT col)` choice, and interviewers check you know it.
- Sanity-check aggregates against a quick total (`SELECT COUNT(*) FROM ...`). Group counts should add up.
- Money: keep integer cents; sum first, divide for display at the end.

## Dialect notes (SQLite vs Postgres)
- SQLite lets you select a non-aggregated, non-grouped column ("bare column") and picks a value from
  some row. Postgres raises an error. Don't rely on it.
- `AVG` of integers: SQLite returns a float; Postgres returns `numeric`. Integer division
  (`7 / 2 = 3`) bites in both; multiply by `1.0` or cast when you need a ratio.
- SQLite has `total(x)`, a SUM that returns 0.0 instead of NULL for no rows. Elsewhere use `COALESCE(SUM(x), 0)`.
- Postgres can `GROUP BY 1` and refer to output aliases in `GROUP BY`; SQLite allows both too.

## How this connects
Aggregates + NULL from **01**. In **03** you'll see a JOIN silently inflate these sums (the fan-out
trap), fixed by aggregating *before* joining. **05** adds conditional aggregation
(`SUM(CASE WHEN ... THEN 1 ELSE 0 END)`) to pivot counts into columns. Window functions in the Analytics
module are aggregates that *don't* collapse rows.
