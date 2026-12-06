# Window functions: ranking and top-N per group

## The idea
`GROUP BY` answers "one row per group". A **window function** answers "for each row, something about
its group", and keeps every row:

```sql
SELECT customer_id, invoice_id, amount_cents,
       SUM(amount_cents) OVER (PARTITION BY customer_id) AS customer_total
FROM invoices;
```

On a toy table with three invoices:

| customer_id | invoice_id | amount_cents | customer_total |
|---|---|---|---|
| 1 | 1 | 29900 | 59800 |
| 1 | 2 | 29900 | 59800 |
| 4 | 19 | 2900 | 2900 |

`OVER (...)` has up to three parts:

- `PARTITION BY` splits rows into independent groups (like GROUP BY, but rows aren't collapsed).
- `ORDER BY` orders rows inside each partition; ranking functions need it.
- a frame (`ROWS BETWEEN ...`), used by running aggregates; that's exercise 09.

Window functions run **after** `WHERE`, `GROUP BY` and `HAVING`, and before the final `ORDER BY`/`LIMIT`.
So you can't write `WHERE ROW_NUMBER() OVER (...) = 1`. Compute it in a CTE, filter outside.

## The three ranking functions
Scores in one partition, highest first:

| score | ROW_NUMBER | RANK | DENSE_RANK |
|---|---|---|---|
| 90 | 1 | 1 | 1 |
| 90 | 2 | 1 | 1 |
| 80 | 3 | 3 | 2 |

- `ROW_NUMBER` always gives 1, 2, 3... Ties are numbered in an **unspecified** order unless you add a
  unique tie-breaker to the `ORDER BY`.
- `RANK` gives ties the same rank and then skips (Olympic medals).
- `DENSE_RANK` gives ties the same rank without gaps.

## The two patterns you will be asked for
**Latest row per group** (dedupe): "each customer's current subscription", "each user's last login".

```sql
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY started_at DESC, subscription_id DESC) AS rn
  FROM subscriptions
)
SELECT ... FROM ranked WHERE rn = 1;
```

**Top-N per group**: same thing with `rn <= N`. Decide with the interviewer whether ties both
make the cut (then `RANK`/`DENSE_RANK`).

## The data
`seed.sql` is the shared Lumen Analytics dataset (a fictional B2B SaaS). Relevant here:
`subscriptions` (customers 1, 4, 12, 13 have more than one), `plans`, `invoices`, `payments`
(negative amounts are refunds), `customers.country` (sometimes NULL). "Today" is 2025-07-01.

## Your task (`exercise.sql`)
Column names and order must match exactly; row order must match the `ORDER BY` given.

1. `latest_subscription_per_customer`: `customer_id, subscription_id, plan_id, status` of each
   customer's most recently started subscription (tie on `started_at`: the higher
   `subscription_id` wins). Customers without subscriptions don't appear. `ORDER BY customer_id`.
2. `mrr_rank_within_plan`: for subscriptions with `status = 'active'` on plans 2 and 3:
   `plan_name` (from `plans.name`), `customer_id, mrr_cents`, `mrr_rank` (`RANK`) and
   `mrr_dense_rank` (`DENSE_RANK`), both by `mrr_cents` descending within the plan.
   `ORDER BY plan_name, mrr_rank, customer_id`. Look at the gap the one discounted customer creates.
3. `top2_customers_by_country`: net payments per customer (sum of `payments.amount_cents` through
   `invoices`, refunds included), then the top 2 customers per country: `country` (NULL shown as
   `'unknown'`), `customer_id, net_paid_cents, rn` (`ROW_NUMBER`, ties broken by lower `customer_id`).
   Customers with no payments don't appear. `ORDER BY country, rn`.
4. `june_invoice_share`: invoices issued in June 2025 that aren't `'void'`: `invoice_id, customer_id,
   amount_cents`, `month_total_cents` (the total of all those invoices, on every row) and
   `pct_of_month` (`100 * amount / total`, rounded to 2 decimals).
   `ORDER BY amount_cents DESC, invoice_id`.

## Interview tips
- Always say which function you picked for ties and why. "ROW_NUMBER, tie-broken by id" is a
  complete answer; "ROW_NUMBER" alone means the result can change between runs.
- `PARTITION BY` vs `GROUP BY`: if the output should have one row per group, it's GROUP BY. If it
  should keep the detail rows and add a group-level number, it's a window.
- The empty window `OVER ()` is the whole result set: perfect for "percent of total".
- Integer division: `100 * 2900 / 895000` is 0 in SQLite and Postgres. Write `100.0 *`.

## SQLite vs Postgres
- Both support the same window syntax (SQLite since 3.25, 2018), including the named
  `WINDOW w AS (...)` clause to reuse a definition.
- Postgres has `DISTINCT ON (customer_id) ... ORDER BY customer_id, started_at DESC`, a shortcut for
  "latest row per group". SQLite doesn't.
- Neither lets you filter a window function in `WHERE`. Some warehouses (Snowflake, BigQuery,
  DuckDB) add `QUALIFY rn = 1` for that.

## How this connects
Exercise 02's `GROUP BY` is the collapsing version of the same idea. Exercise 09 adds frames to get
running totals and `LAG`/`LEAD`; 10 uses `ROW_NUMBER` for gaps-and-islands; 12 uses `LAG` per
customer for the MRR bridge.
