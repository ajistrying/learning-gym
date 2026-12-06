-- 09 Running totals, moving averages, LAG/LEAD. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it (CTEs are fine).

-- name: monthly_cash_running_total
-- month ('YYYY-MM' of paid_at), net_cents (payments incl. refunds), running_total_cents, ORDER BY month
SELECT 1 WHERE 0;

-- name: daily_logins_moving_avg
-- day, logins, avg_last_7_rows, avg_last_7_days (both 2 decimals), one row per day that HAS logins, ORDER BY day
SELECT 1 WHERE 0;

-- name: mom_cash_change
-- month, net_cents, prev_net_cents, change_pct (1 decimal; NULL for the first month), ORDER BY month
SELECT 1 WHERE 0;

-- name: repeat_tickets_within_week
-- customer_id, ticket_id, next_ticket_id, days_to_next (1 decimal) where the customer's next ticket
-- was opened less than 7 days later, ORDER BY customer_id, ticket_id
SELECT 1 WHERE 0;
