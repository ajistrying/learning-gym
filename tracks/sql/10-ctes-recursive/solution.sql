-- name: june_daily_active_customers
WITH RECURSIVE spine(day) AS (
  SELECT '2025-06-01'
  UNION ALL
  SELECT date(day, '+1 day') FROM spine WHERE day < '2025-06-30'
), activity AS (
  SELECT date(e.occurred_at) AS day, COUNT(DISTINCT u.customer_id) AS active_customers
  FROM events e
  JOIN users u ON u.user_id = e.user_id
  GROUP BY day
)
SELECT s.day, COALESCE(a.active_customers, 0) AS active_customers
FROM spine s
LEFT JOIN activity a ON a.day = s.day
ORDER BY s.day;

-- name: active_streaks
WITH active_days AS (
  SELECT DISTINCT u.customer_id, date(e.occurred_at) AS day
  FROM events e
  JOIN users u ON u.user_id = e.user_id
), islands AS (
  SELECT customer_id, day,
         julianday(day) - ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY day) AS grp
  FROM active_days
)
SELECT customer_id,
       MIN(day) AS streak_start,
       MAX(day) AS streak_end,
       COUNT(*) AS days
FROM islands
GROUP BY customer_id, grp
HAVING COUNT(*) >= 3
ORDER BY days DESC, customer_id, streak_start;

-- name: account_tree
WITH RECURSIVE tree(customer_id, depth, path) AS (
  SELECT c.customer_id, 0, c.name
  FROM customers c
  WHERE c.customer_id = :root_customer_id
  UNION ALL
  SELECT h.customer_id, t.depth + 1, t.path || ' > ' || c.name
  FROM tree t
  JOIN account_parents h ON h.parent_customer_id = t.customer_id
  JOIN customers c       ON c.customer_id = h.customer_id
)
SELECT customer_id, depth, path
FROM tree
ORDER BY path;

-- name: tree_mrr_rollup
WITH RECURSIVE tree(customer_id) AS (
  SELECT :root_customer_id
  UNION
  SELECT h.customer_id
  FROM tree t
  JOIN account_parents h ON h.parent_customer_id = t.customer_id
)
SELECT COUNT(DISTINCT t.customer_id) AS accounts,
       COALESCE(SUM(s.mrr_cents), 0) AS total_mrr_cents
FROM tree t
LEFT JOIN subscriptions s ON s.customer_id = t.customer_id AND s.status IN ('active', 'past_due');
