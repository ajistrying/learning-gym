# Running totals, moving averages, LAG and LEAD

## Frames: which rows does the window see?
Add `ORDER BY` inside `OVER` to an aggregate and it becomes a running aggregate. The **frame**
says exactly which rows around the current one are included:

```sql
SUM(net) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)  -- running total
AVG(x)   OVER (ORDER BY day   ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)          -- last 7 rows
```

| month | net | running total |
|---|---|---|
| 2025-01 | 100 | 100 |
| 2025-02 | 50 | 150 |
| 2025-03 | -20 | 130 |

**The default frame trap.** With `ORDER BY` and no frame, the default is
`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. `RANGE` includes all *peers* (rows with an
equal `ORDER BY` value), so two rows on the same day both show the total including both. Write the
frame out when it matters.

## ROWS vs RANGE, and why gaps matter
`ROWS` counts physical rows. `RANGE` with an offset compares **values** of the `ORDER BY`
expression. Days with no logins have no row:

| day | logins | ROWS 1 PRECEDING (sum) | RANGE 1 PRECEDING over julianday (sum) |
|---|---|---|---|
| 05-07 | 5 | 5 + 2 = 7 | 5 + 2 = 7 |
| 05-09 | 2 | 2 + 5 = 7 (reaches back 2 days!) | 2 (05-08 had nothing) |

So a "7-day moving average" with `ROWS` is really "the last 7 days that had data". For a calendar
window either fill the gaps with a date spine first (exercise 10), or use
`SUM(...) OVER (ORDER BY julianday(day) RANGE BETWEEN 6 PRECEDING AND CURRENT ROW) / 7.0`.

## LAG and LEAD
`LAG(x)` is x from the previous row in the window order; `LEAD(x)` from the next. They're how you
compare a row with its neighbour without a self-join:

```sql
SELECT month, revenue,
       LAG(revenue) OVER (ORDER BY month) AS prev,
       100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month) AS pct
FROM monthly;
```

The first row's `LAG` is NULL, and so is anything computed from it: that is the honest answer
("no previous month"), not 0. `LAG(x, 1, 0)` supplies a default when you do want one.

## The data
`payments.paid_at` and `events.occurred_at` mix `'2025-05-02 06:12:00'` and `'2025-05-02T06:12:00'`.
`date(...)` and `julianday(...)` parse both; `substr(paid_at, 1, 7)` gives `'YYYY-MM'` for both.
`payments.amount_cents` is negative for refunds. Events cover May and June 2025 only.

## Your task (`exercise.sql`)
1. `monthly_cash_running_total`: one row per month that has payments: `month` (`'YYYY-MM'` of
   `paid_at`), `net_cents` (sum of `amount_cents`, refunds included) and `running_total_cents`.
   `ORDER BY month`.
2. `daily_logins_moving_avg`: one row per day that has at least one `'login'` event: `day`
   (`'YYYY-MM-DD'`), `logins`, `avg_last_7_rows` (average of this row and the 6 rows before it) and
   `avg_last_7_days` (sum of logins on this day and the 6 calendar days before, divided by 7, so
   missing days count as zero). Both rounded to 2 decimals. `ORDER BY day`.
3. `mom_cash_change`: `month, net_cents, prev_net_cents` (previous month's), `change_pct`
   (`100 * (net - prev) / prev`, rounded to 1 decimal; NULL for the first month). `ORDER BY month`.
4. `repeat_tickets_within_week`: for each support ticket, look at the same customer's **next**
   ticket (ordered by actual open time, then `ticket_id`). Return the pairs where the next one was
   opened less than 7 days later: `customer_id, ticket_id, next_ticket_id, days_to_next` (days as a
   decimal, rounded to 1). `ORDER BY customer_id, ticket_id`.

## Interview tips
- Aggregate to the grain you need (per month, per day) in a CTE, *then* apply the window. Windowing
  over raw rows and then grouping is a common source of wrong answers.
- Say the frame out loud. "Rolling 7 days" and "last 7 data points" are different metrics.
- For period-over-period, ask about missing periods: if a month had zero revenue there's no row,
  and `LAG` silently compares with two months ago. A spine fixes it.
- Sort timestamps that mix formats by `julianday(...)`, not by the raw text (`' '` sorts before `'T'`).

## SQLite vs Postgres
- SQLite supports `RANGE` with numeric offsets only, so convert dates with `julianday()`. Postgres
  accepts interval offsets directly: `RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW`
  over a `date` column.
- Both support `GROUPS` frames and `EXCLUDE` (SQLite since 3.28).
- Rounding: Postgres `round(double precision, int)` doesn't exist; cast to `numeric` first.

## How this connects
Builds on 08's `OVER (PARTITION BY ...)`. The date spine you'd use to fill gaps is in 10, and
12 uses `LAG` per customer to classify each month's MRR change.
