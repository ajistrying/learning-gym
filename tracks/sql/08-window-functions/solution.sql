-- name: latest_subscription_per_customer
WITH ranked AS (
  SELECT customer_id, subscription_id, plan_id, status,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY started_at DESC, subscription_id DESC) AS rn
  FROM subscriptions
)
SELECT customer_id, subscription_id, plan_id, status
FROM ranked
WHERE rn = 1
ORDER BY customer_id;

-- name: mrr_rank_within_plan
SELECT p.name AS plan_name,
       s.customer_id,
       s.mrr_cents,
       RANK()       OVER w AS mrr_rank,
       DENSE_RANK() OVER w AS mrr_dense_rank
FROM subscriptions s
JOIN plans p ON p.plan_id = s.plan_id
WHERE s.status = 'active' AND s.plan_id IN (2, 3)
WINDOW w AS (PARTITION BY s.plan_id ORDER BY s.mrr_cents DESC)
ORDER BY plan_name, mrr_rank, s.customer_id;

-- name: top2_customers_by_country
WITH net AS (
  SELECT i.customer_id, SUM(p.amount_cents) AS net_paid_cents
  FROM payments p
  JOIN invoices i ON i.invoice_id = p.invoice_id
  GROUP BY i.customer_id
), ranked AS (
  SELECT COALESCE(c.country, 'unknown') AS country,
         n.customer_id,
         n.net_paid_cents,
         ROW_NUMBER() OVER (PARTITION BY COALESCE(c.country, 'unknown')
                            ORDER BY n.net_paid_cents DESC, n.customer_id) AS rn
  FROM net n
  JOIN customers c ON c.customer_id = n.customer_id
)
SELECT country, customer_id, net_paid_cents, rn
FROM ranked
WHERE rn <= 2
ORDER BY country, rn;

-- name: june_invoice_share
SELECT invoice_id,
       customer_id,
       amount_cents,
       SUM(amount_cents) OVER ()                                AS month_total_cents,
       ROUND(100.0 * amount_cents / SUM(amount_cents) OVER (), 2) AS pct_of_month
FROM invoices
WHERE issued_at >= '2025-06-01' AND issued_at < '2025-07-01'
  AND status <> 'void'
ORDER BY amount_cents DESC, invoice_id;
