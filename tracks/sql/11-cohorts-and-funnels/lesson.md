# Cohort retention and conversion funnels

## Cohorts
A **cohort** is a group of customers who started at the same time. Retention asks: of the customers
who started in period P, what share is still active N months later? Comparing cohorts tells you
whether the product is getting stickier, which a single "churn rate" hides.

Every cohort query is the same four steps:

1. **Assign** each customer to a cohort (their first paying month, grouped here by quarter).
2. **Expand** to one row per customer per offset N you care about (`CROSS JOIN` the offsets).
3. **Censor**: drop (customer, N) pairs whose target month is still in the future.
4. **Flag** each pair active or not, then aggregate per (cohort, N).

```
cohort   eligible  m0     m3     m6     m12
2023-Q2  5         100%   100%   100%   60%
2024-Q3  2         100%   100%   100%   (not observable yet)
```

**Right-censoring** is the classic mistake: a customer who joined 4 months ago hasn't *had* a
month 12. Counting them as "not retained" makes your newest cohorts look terrible. Leave the cell
empty (NULL) instead.

## Pivoting
SQL returns long data (`cohort, n, pct`); people read wide matrices. Pivot with conditional
aggregation:

```sql
SELECT cohort,
       MAX(CASE WHEN n = 0 THEN pct END) AS m0,
       MAX(CASE WHEN n = 3 THEN pct END) AS m3
FROM long_table GROUP BY cohort;
```

A missing (cohort, n) row gives `NULL`: exactly the censoring behaviour you want.

## Funnels with time windows
A funnel counts how many users reach each step **in order**. Without time windows, "logged in,
then created a report" counts someone who logged in in May and made a report for an unrelated
reason in a year. A real funnel says: step 2 must happen within W days *after* step 1, step 3
within W days after step 2.

```
login ──(≤ W days)──> dashboard_viewed ──(≤ W days)──> report_created
  58                       ?                               ?
```

Pattern: one CTE per step, each holding `(user_id, time the user first reached this step)`, each
joined to the previous step with `e.t >= prev.t AND e.t < prev.t + :window_days`.

## The data
- "Paying" means a subscription with `mrr_cents IS NOT NULL` (trials have NULL). A customer's
  cohort is the quarter of their first paying subscription's `started_at`, formatted `'YYYY-Qn'`
  (e.g. `'2023-Q2'`). Customers who only ever trialed have no cohort.
- Month offsets are measured from the first day of the customer's own first paying month. A
  customer is **active** in the month starting on day M if some paying subscription has
  `started_at` before the first day of the following month and `ended_at` NULL or `>= M`. A
  customer who churns and comes back counts as active again (that's a choice; say it).
- "Today" is 2025-07-01, so the last observable month starts `'2025-06-01'`.
- Events: use `julianday(occurred_at)` as the time (mixed `T`/space formats). Only events whose
  `user_id` exists in `users`.

## Your task (`exercise.sql`)
1. `cohort_retention`: one row per cohort and offset N in (0, 3, 6, 12) that has at least one
   eligible customer: `cohort, months_since, eligible` (customers whose month N starts on or
   before `'2025-06-01'`), `retained` (of those, active in month N), `retention_pct`
   (`100 * retained / eligible`, 1 decimal). `ORDER BY cohort, months_since`.
2. `retention_matrix`: the same percentages pivoted: `cohort, m0, m3, m6, m12`, NULL where no
   customer of that cohort is eligible yet. `ORDER BY cohort`.
3. `activation_funnel` (param `:window_days`): one row with `logged_in` (users with any login),
   `viewed_dashboard` (of those, users with a `dashboard_viewed` at or after their **first** login
   and less than `:window_days` days after it), `created_report` (of those, users with a
   `report_created` at or after their **first qualifying** dashboard view and less than
   `:window_days` days after it). Tested with 7 and 30.

## Interview tips
- Clarify definitions before writing SQL: what's the cohort date (signup, first payment, first
  value)? What counts as active? Calendar months or 30-day periods? Do returners count?
- Talk about censoring unprompted; it's the most common bug interviewers plant.
- Small cohorts make percentages jumpy (a cohort of 2 can only be 0, 50 or 100%). Show
  `eligible` next to every percentage.
- For funnels, state the window and the ordering rule ("each step after the previous one") and
  offer the unwindowed number as a sanity check.

## SQLite vs Postgres
- Postgres: `date_trunc('quarter', started_at)`, `to_char(..., 'YYYY-"Q"Q')`, `generate_series` for
  offsets, `COUNT(*) FILTER (WHERE active)` and `crosstab()` (tablefunc) for pivots.
- SQLite: build quarters with `strftime('%m')`, use `VALUES (0), (3), (6), (12)` for offsets, and
  `SUM(CASE ...)`/`MAX(CASE ...)` for pivots. `EXISTS (...)` evaluates to 0/1, so you can `SUM` it.
- Postgres timestamps subtract to intervals: `e.t < prev.t + interval '7 days'`.

## How this connects
Uses 10's CTE layering and 04's `EXISTS`. The "active in month M" condition is the same
point-in-time check that 12 uses for MRR. Funnels with windows are the event-data version of 09's
`LEAD` (the next step after this one).
