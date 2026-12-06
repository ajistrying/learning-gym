-- name: monthly_cash_running_total
WITH monthly AS (
  SELECT substr(paid_at, 1, 7) AS month, SUM(amount_cents) AS net_cents
  FROM payments
  GROUP BY month
)
SELECT month,
       net_cents,
       SUM(net_cents) OVER (ORDER BY month
                            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total_cents
FROM monthly
ORDER BY month;

-- name: daily_logins_moving_avg
WITH daily AS (
  SELECT date(occurred_at) AS day, COUNT(*) AS logins
  FROM events
  WHERE event_type = 'login'
  GROUP BY day
)
SELECT day,
       logins,
       ROUND(AVG(logins) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg_last_7_rows,
       ROUND(SUM(logins) OVER (ORDER BY julianday(day)
                               RANGE BETWEEN 6 PRECEDING AND CURRENT ROW) / 7.0, 2) AS avg_last_7_days
FROM daily
ORDER BY day;

-- name: mom_cash_change
WITH monthly AS (
  SELECT substr(paid_at, 1, 7) AS month, SUM(amount_cents) AS net_cents
  FROM payments
  GROUP BY month
)
SELECT month,
       net_cents,
       LAG(net_cents) OVER (ORDER BY month) AS prev_net_cents,
       ROUND(100.0 * (net_cents - LAG(net_cents) OVER (ORDER BY month))
                   / LAG(net_cents) OVER (ORDER BY month), 1) AS change_pct
FROM monthly
ORDER BY month;

-- name: repeat_tickets_within_week
WITH t AS (
  SELECT customer_id, ticket_id, opened_at,
         LEAD(ticket_id) OVER w AS next_ticket_id,
         LEAD(opened_at) OVER w AS next_opened_at
  FROM support_tickets
  WINDOW w AS (PARTITION BY customer_id ORDER BY julianday(opened_at), ticket_id)
)
SELECT customer_id,
       ticket_id,
       next_ticket_id,
       ROUND(julianday(next_opened_at) - julianday(opened_at), 1) AS days_to_next
FROM t
WHERE julianday(next_opened_at) - julianday(opened_at) < 7
ORDER BY customer_id, ticket_id;
