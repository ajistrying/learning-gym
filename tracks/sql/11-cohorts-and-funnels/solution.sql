-- name: cohort_retention
WITH cohorts AS (
  SELECT customer_id,
         date(MIN(started_at), 'start of month') AS first_month,
         strftime('%Y', MIN(started_at)) || '-Q'
           || ((CAST(strftime('%m', MIN(started_at)) AS INTEGER) + 2) / 3) AS cohort
  FROM subscriptions
  WHERE mrr_cents IS NOT NULL            -- trials don't make you a paying customer
  GROUP BY customer_id
), offsets(n) AS (
  VALUES (0), (3), (6), (12)
), grid AS (                             -- one row per customer per offset they are old enough for
  SELECT c.cohort, c.customer_id, o.n,
         date(c.first_month, '+' || o.n || ' months') AS month_start
  FROM cohorts c CROSS JOIN offsets o
  WHERE date(c.first_month, '+' || o.n || ' months') <= '2025-06-01'
), flagged AS (
  SELECT g.*,
         EXISTS (SELECT 1 FROM subscriptions s
                 WHERE s.customer_id = g.customer_id
                   AND s.mrr_cents IS NOT NULL
                   AND s.started_at < date(g.month_start, '+1 month')
                   AND (s.ended_at IS NULL OR s.ended_at >= g.month_start)) AS active
  FROM grid g
)
SELECT cohort,
       n           AS months_since,
       COUNT(*)    AS eligible,
       SUM(active) AS retained,
       ROUND(100.0 * SUM(active) / COUNT(*), 1) AS retention_pct
FROM flagged
GROUP BY cohort, n
ORDER BY cohort, n;

-- name: retention_matrix
WITH cohorts AS (
  SELECT customer_id,
         date(MIN(started_at), 'start of month') AS first_month,
         strftime('%Y', MIN(started_at)) || '-Q'
           || ((CAST(strftime('%m', MIN(started_at)) AS INTEGER) + 2) / 3) AS cohort
  FROM subscriptions
  WHERE mrr_cents IS NOT NULL
  GROUP BY customer_id
), offsets(n) AS (
  VALUES (0), (3), (6), (12)
), flagged AS (
  SELECT c.cohort, o.n,
         EXISTS (SELECT 1 FROM subscriptions s
                 WHERE s.customer_id = c.customer_id
                   AND s.mrr_cents IS NOT NULL
                   AND s.started_at < date(c.first_month, '+' || (o.n + 1) || ' months')
                   AND (s.ended_at IS NULL OR s.ended_at >= date(c.first_month, '+' || o.n || ' months'))) AS active
  FROM cohorts c CROSS JOIN offsets o
  WHERE date(c.first_month, '+' || o.n || ' months') <= '2025-06-01'
), pct AS (
  SELECT cohort, n, ROUND(100.0 * SUM(active) / COUNT(*), 1) AS p
  FROM flagged
  GROUP BY cohort, n
)
SELECT cohort,
       MAX(CASE WHEN n = 0  THEN p END) AS m0,
       MAX(CASE WHEN n = 3  THEN p END) AS m3,
       MAX(CASE WHEN n = 6  THEN p END) AS m6,
       MAX(CASE WHEN n = 12 THEN p END) AS m12
FROM pct
GROUP BY cohort
ORDER BY cohort;

-- name: activation_funnel
WITH ev AS (                             -- known users only: drop anonymous and orphaned events
  SELECT e.user_id, e.event_type, julianday(e.occurred_at) AS t
  FROM events e
  JOIN users u ON u.user_id = e.user_id
), step1 AS (
  SELECT user_id, MIN(t) AS t FROM ev WHERE event_type = 'login' GROUP BY user_id
), step2 AS (
  SELECT s.user_id, MIN(e.t) AS t
  FROM step1 s
  JOIN ev e ON e.user_id = s.user_id AND e.event_type = 'dashboard_viewed'
           AND e.t >= s.t AND e.t < s.t + :window_days
  GROUP BY s.user_id
), step3 AS (
  SELECT s.user_id, MIN(e.t) AS t
  FROM step2 s
  JOIN ev e ON e.user_id = s.user_id AND e.event_type = 'report_created'
           AND e.t >= s.t AND e.t < s.t + :window_days
  GROUP BY s.user_id
)
SELECT (SELECT COUNT(*) FROM step1) AS logged_in,
       (SELECT COUNT(*) FROM step2) AS viewed_dashboard,
       (SELECT COUNT(*) FROM step3) AS created_report;
