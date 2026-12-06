# SaaS metrics interview set: MRR, churn, reactivation, NRR

## Why this set
When you're embedded with a customer, their data team asks for these numbers in week one, and
they're a staple of analytics screens. The SQL isn't exotic; the hard part is precise definitions.

## The definitions
**MRR (monthly recurring revenue)** on a date: the sum of `mrr_cents` of every paying subscription
running on that date. A subscription runs on date M when `started_at <= M` and
(`ended_at IS NULL` or `ended_at >= M`). Trials (`mrr_cents` NULL) are not revenue.

**The MRR bridge** explains why MRR changed from one month to the next, per customer:

| prev MRR | this MRR | bucket |
|---|---|---|
| 0 | > 0, never paid before | new |
| 0 | > 0, paid before | reactivation |
| > 0 | 0 | churn |
| > 0 | higher | expansion |
| > 0 | lower, still > 0 | contraction |

It must **reconcile**: `MRR(m) - MRR(m-1) = new + expansion + reactivation - contraction - churn`.
If your bridge doesn't balance, a customer is double counted or missing. The tests check this.

**NRR (net revenue retention)** over a period: take the customers paying at the start; their MRR at
the end divided by their MRR at the start. New customers are excluded; expansion counts. **GRR**
(gross) is the same but each customer is capped at their starting MRR, so it can't exceed 100%.

```
start: A 100, B 100, C 100          end: A 150 (expanded), B 0 (churned), C 100, D 80 (new)
NRR = (150 + 0 + 100) / 300 = 83%   GRR = (100 + 0 + 100) / 300 = 67%   D is ignored
```

**Reactivation vs plan change.** In this data a plan change closes the old subscription and opens
a new one the next day (customer 1: ended 2024-03-31, restarted 2024-04-01). That's not churn. A
reactivation has a real gap (customer 4 was away for months).

## Building blocks
- Month spine with a recursive CTE (exercise 10): `'2024-06-01'`, `date(m, '+1 month')`, ...
- Customer x month grid: `customers CROSS JOIN months LEFT JOIN subscriptions ON <runs on M>`,
  `COALESCE(SUM(mrr_cents), 0)`. Every customer gets a row every month, even at 0, so `LAG` compares
  consecutive months.
- `LAG(mrr) OVER (PARTITION BY customer_id ORDER BY month_start)` for the previous month.

## The data
`subscriptions(customer_id, plan_id, status, started_at, ended_at, seats, mrr_cents)`, dates as
`'YYYY-MM-DD'`. Measure everything on the **first day of each month**. "Today" is 2025-07-01. Note
the realistic oddities: customer 20 pays a discounted 8900 on a 9900 plan; trials have NULL MRR;
`past_due` subscriptions still count as MRR (they haven't ended).

## Your task (`exercise.sql`)
1. `mrr_by_month`: months `'2024-07'` through `'2025-06'` (12 rows, `'YYYY-MM'`), measured on the
   1st: `month, mrr_cents, paying_customers` (distinct customers with a paying subscription that
   day). `ORDER BY month`.
2. `mrr_movements`: the bridge for the same 12 months, comparing each month's 1st with the
   previous month's 1st (so `'2024-07'` compares with 2024-06-01): `month, new_cents,
   expansion_cents, contraction_cents, churned_cents, reactivation_cents`, all as positive amounts
   (0 when nothing happened). "Paid before" for reactivation means the customer had a paying
   subscription that **ended before** this month's 1st. `ORDER BY month`.
3. `net_revenue_retention` (params `:start_month`, `:end_month`, both `'YYYY-MM-01'`): one row:
   `start_customers` (customers with MRR > 0 on start), `start_mrr_cents`, `end_mrr_cents` (the
   same customers' MRR on end), `nrr_pct`, `grr_pct` (1 decimal).
4. `reactivated_customers`: customers who came back after a gap. Look at each customer's paying
   subscriptions in start order; a row is a reactivation when the previous one ended and this one
   started **more than 1 day** after that end. `customer_id, name, churned_on` (previous
   `ended_at`), `reactivated_on` (`started_at`), `days_away` (whole days between them).
   `ORDER BY reactivated_on, customer_id`.

The tests also run your bridge and NRR on a modified copy where one customer adds an add-on
(expansion) and another downgrades (contraction), since the base data has neither in this window.

## Interview tips
- Ask: snapshot on the 1st or the last day? Are trials, past-due and paused accounts revenue? Are
  annual contracts divided by 12? Write the answers in a comment at the top of the query.
- Show the bridge before NRR; NRR without a reconciling bridge is hard to trust.
- Logo churn (customers) and revenue churn (dollars) tell different stories; report both.
- Mention that `mrr_cents` stored on the subscription is a simplification: real systems derive it
  from price x quantity x discounts, and history needs a changelog table, not current state.

## SQLite vs Postgres
- Postgres: `generate_series('2024-07-01'::date, '2025-06-01', interval '1 month')` replaces the
  recursive spine; `daterange(started_at, ended_at, '[]') @> month_start` expresses "runs on M".
- SQLite's two-argument `MIN(a, b)` is a scalar function; Postgres spells it `LEAST(a, b)`.
- SQLite needs `CAST(julianday(a) - julianday(b) AS INTEGER)` for a day count; in Postgres,
  subtracting two `date` values already gives an integer number of days.

## How this connects
Combines 10's month spine, 09's `LAG` and 11's point-in-time "active on M" check. The
reactivation rule is a gaps-and-islands question in disguise: a gap of more than one day starts
a new island of paying.
