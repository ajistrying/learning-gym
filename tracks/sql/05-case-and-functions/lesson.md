# CASE, pivots, string and date functions

## CASE is SQL's if/else, and it's an expression
```sql
CASE
  WHEN amount_cents >= 100000 THEN 'large'
  WHEN amount_cents >= 10000  THEN 'medium'
  ELSE 'small'                -- no ELSE => NULL
END
```
Branches are tested top to bottom; the first TRUE wins. Because it's an expression, it can go
anywhere a value can: `SELECT`, `WHERE`, `ORDER BY`, and **inside aggregates**.

## Conditional aggregation = pivot
`support_tickets` (normalized priority):

| customer_id | priority |
|---|---|
| 3 | high |
| 3 | high |
| 3 | low |

```sql
SELECT customer_id,
       SUM(CASE WHEN priority = 'high' THEN 1 ELSE 0 END) AS n_high,
       SUM(CASE WHEN priority = 'low'  THEN 1 ELSE 0 END) AS n_low
FROM support_tickets GROUP BY customer_id;
-- 3 | 2 | 1
```
Rows become columns, with one pass over the table. This is the workhorse of "metrics by segment" queries.

## Normalize, then group
Real data in this table: `'High'`, `' high'`, `'high'`, `'URGENT'`, `NULL`. `GROUP BY priority` gives
11 groups. `lower(trim(priority))` gives 4 plus NULL. Useful string functions in SQLite: `lower`,
`upper`, `trim`, `substr(s, start, len)` (1-based), `instr(s, needle)` (0 if absent), `replace`,
`length`, `||` for concatenation.

## Dates in SQLite are TEXT (or numbers)
SQLite has no date type; ISO-8601 strings sort correctly and the date functions parse them (both
`2025-06-01 10:00:00` and `2025-06-01T10:00:00`):

| expression | result |
|---|---|
| `date('2025-06-15 10:30:00')` | `2025-06-15` |
| `strftime('%Y-%m', '2025-06-15T10:30:00')` | `2025-06` |
| `date('2025-06-15', 'start of month', '+1 month')` | `2025-07-01` |
| `julianday('2025-07-01') - julianday('2025-06-15')` | `16.0` (days, float) |
| `(julianday(b) - julianday(a)) * 24` | hours between a and b |

A function given NULL returns NULL, which is usually what you want for "not closed yet".

## Your task (`exercise.sql`)
"Today" is the fixed date `'2025-07-01'`, never `date('now')` (the tests must not depend on the clock).
1. `tickets_by_priority`: `priority, n_tickets` with priority normalized (`lower(trim(...))`) and NULL
   shown as `'unset'`, `ORDER BY priority`.
2. `ticket_priority_pivot`: `customer_id, n_low, n_normal, n_high, n_urgent, n_unset`: one row per
   customer that has tickets, counting tickets by normalized priority (`n_unset` = NULL priority),
   `ORDER BY customer_id`.
3. `open_invoice_aging`: for invoices with status `'open'`: `invoice_id, days_overdue, bucket`.
   `days_overdue` = whole days from `due_at` to 2025-07-01 (`CAST(... AS INTEGER)`; 0 or negative if
   not yet past due). `bucket` = `'not due'` (<= 0 days), `'1-30'`, `'31-60'`, or `'61+'`.
   `ORDER BY invoice_id`.
4. `new_users_by_month`: `month, n_users` for users created in 2025, `month` formatted `'YYYY-MM'`,
   `ORDER BY month`. Months with no signups don't appear.
5. `top_email_domains`: `domain, n_users`: the part of `email` after `@`, lower-cased and trimmed,
   ignoring NULL emails; top 5 by `n_users DESC`, then `domain` ascending.
6. `ticket_resolution_hours`: for customer 3's tickets: `ticket_id, hours_to_close, sla`.
   `hours_to_close` = hours between `opened_at` and `closed_at`, rounded to 1 decimal (NULL if open).
   `sla` = `'open'` if not closed, `'within_sla'` if closed within 72 hours, else `'breached'`.
   `ORDER BY ticket_id`.

## Interview tips
- Show the raw distinct values before normalizing (`SELECT priority, COUNT(*) ... GROUP BY 1`).
  It's the fastest way to find the mess, and interviewers like seeing you check.
- Put the "today" date in one place (a literal or a CTE) so the query is reproducible.
- Order the CASE branches from most to least specific; overlapping conditions are a classic bug.

## Dialect notes (SQLite vs Postgres)
| task | SQLite | Postgres |
|---|---|---|
| month bucket | `strftime('%Y-%m', ts)` | `date_trunc('month', ts)` / `to_char(ts, 'YYYY-MM')` |
| days between | `julianday(b) - julianday(a)` | `b::date - a::date` (int) or `b - a` (interval) |
| add time | `date(d, '+30 days')` | `d + interval '30 days'` |
| find in string | `instr(s, '@')` | `strpos(s, '@')` / `split_part(email, '@', 2)` |
| filtered count | `SUM(CASE ...)` or `COUNT(*) FILTER (WHERE ...)` (3.30+) | `COUNT(*) FILTER (WHERE ...)` |

Postgres `lower`/`trim`/`substr`/`COALESCE` behave the same. `iif(cond, a, b)` is SQLite/SQL Server only.

## How this connects
The pivot is **02**'s GROUP BY plus CASE. Normalizing with `lower(trim())` is step one of cleaning in
**06**, where the same tools also fix types and dates. The Analytics module's cohort and funnel
queries are mostly `strftime` buckets plus conditional aggregation.
