-- name: mrr_by_month
WITH RECURSIVE months(month_start) AS (
  SELECT '2024-07-01'
  UNION ALL
  SELECT date(month_start, '+1 month') FROM months WHERE month_start < '2025-06-01'
)
SELECT substr(m.month_start, 1, 7)          AS month,
       COALESCE(SUM(s.mrr_cents), 0)        AS mrr_cents,
       COUNT(DISTINCT s.customer_id)        AS paying_customers
FROM months m
LEFT JOIN subscriptions s
       ON s.mrr_cents IS NOT NULL
      AND s.started_at <= m.month_start
      AND (s.ended_at IS NULL OR s.ended_at >= m.month_start)
GROUP BY m.month_start
ORDER BY m.month_start;

-- name: mrr_movements
WITH RECURSIVE months(month_start) AS (
  SELECT '2024-06-01'
  UNION ALL
  SELECT date(month_start, '+1 month') FROM months WHERE month_start < '2025-06-01'
), cust_month AS (                       -- every customer x every month, 0 when not paying
  SELECT c.customer_id, m.month_start,
         COALESCE(SUM(s.mrr_cents), 0) AS mrr
  FROM customers c
  CROSS JOIN months m
  LEFT JOIN subscriptions s
         ON s.customer_id = c.customer_id
        AND s.mrr_cents IS NOT NULL
        AND s.started_at <= m.month_start
        AND (s.ended_at IS NULL OR s.ended_at >= m.month_start)
  GROUP BY c.customer_id, m.month_start
), with_prev AS (
  SELECT customer_id, month_start, mrr,
         LAG(mrr) OVER (PARTITION BY customer_id ORDER BY month_start) AS prev_mrr,
         EXISTS (SELECT 1 FROM subscriptions s
                 WHERE s.customer_id = cm.customer_id AND s.mrr_cents IS NOT NULL
                   AND s.started_at < cm.month_start
                   AND s.ended_at IS NOT NULL AND s.ended_at < cm.month_start) AS paid_before
  FROM cust_month cm
)
SELECT substr(month_start, 1, 7) AS month,
       SUM(CASE WHEN prev_mrr = 0 AND mrr > 0 AND NOT paid_before THEN mrr ELSE 0 END)  AS new_cents,
       SUM(CASE WHEN prev_mrr > 0 AND mrr > prev_mrr THEN mrr - prev_mrr ELSE 0 END)   AS expansion_cents,
       SUM(CASE WHEN mrr > 0 AND mrr < prev_mrr THEN prev_mrr - mrr ELSE 0 END)        AS contraction_cents,
       SUM(CASE WHEN prev_mrr > 0 AND mrr = 0 THEN prev_mrr ELSE 0 END)                AS churned_cents,
       SUM(CASE WHEN prev_mrr = 0 AND mrr > 0 AND paid_before THEN mrr ELSE 0 END)     AS reactivation_cents
FROM with_prev
WHERE prev_mrr IS NOT NULL
GROUP BY month_start
ORDER BY month_start;

-- name: net_revenue_retention
WITH cust AS (
  SELECT c.customer_id,
         (SELECT COALESCE(SUM(mrr_cents), 0) FROM subscriptions s
          WHERE s.customer_id = c.customer_id AND s.mrr_cents IS NOT NULL
            AND s.started_at <= :start_month AND (s.ended_at IS NULL OR s.ended_at >= :start_month)) AS start_mrr,
         (SELECT COALESCE(SUM(mrr_cents), 0) FROM subscriptions s
          WHERE s.customer_id = c.customer_id AND s.mrr_cents IS NOT NULL
            AND s.started_at <= :end_month AND (s.ended_at IS NULL OR s.ended_at >= :end_month)) AS end_mrr
  FROM customers c
)
SELECT COUNT(*)                                          AS start_customers,
       SUM(start_mrr)                                    AS start_mrr_cents,
       SUM(end_mrr)                                      AS end_mrr_cents,
       ROUND(100.0 * SUM(end_mrr) / SUM(start_mrr), 1)   AS nrr_pct,
       ROUND(100.0 * SUM(MIN(end_mrr, start_mrr)) / SUM(start_mrr), 1) AS grr_pct
FROM cust
WHERE start_mrr > 0;

-- name: reactivated_customers
WITH s AS (
  SELECT customer_id, subscription_id, started_at,
         LAG(ended_at) OVER (PARTITION BY customer_id ORDER BY started_at, subscription_id) AS prev_ended_at
  FROM subscriptions
  WHERE mrr_cents IS NOT NULL
)
SELECT c.customer_id,
       c.name,
       s.prev_ended_at              AS churned_on,
       s.started_at                 AS reactivated_on,
       CAST(julianday(s.started_at) - julianday(s.prev_ended_at) AS INTEGER) AS days_away
FROM s
JOIN customers c ON c.customer_id = s.customer_id
WHERE s.prev_ended_at IS NOT NULL
  AND julianday(s.started_at) - julianday(s.prev_ended_at) > 1   -- a next-day start is a plan change, not a win-back
ORDER BY s.started_at, c.customer_id;
