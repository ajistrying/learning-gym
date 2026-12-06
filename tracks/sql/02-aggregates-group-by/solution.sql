-- name: users_per_customer
SELECT customer_id,
       COUNT(*)     AS n_users,
       COUNT(email) AS n_with_email,
       COUNT(role)  AS n_with_role
FROM users
GROUP BY customer_id
ORDER BY customer_id;

-- name: payments_by_method
SELECT method,
       COUNT(*)          AS n_payments,
       SUM(amount_cents) AS net_cents
FROM payments
GROUP BY method
ORDER BY method;

-- name: plan_history
SELECT customer_id,
       COUNT(*)                AS n_subscriptions,
       COUNT(DISTINCT plan_id) AS n_distinct_plans
FROM subscriptions
GROUP BY customer_id
HAVING COUNT(*) > 1
ORDER BY customer_id;

-- name: busy_customers
SELECT customer_id, COUNT(*) AS n_tickets
FROM support_tickets
GROUP BY customer_id
HAVING COUNT(*) >= 4
ORDER BY n_tickets DESC, customer_id;

-- name: csat_summary
SELECT COUNT(*)                           AS n_tickets,
       COUNT(csat)                        AS n_rated,
       ROUND(AVG(csat), 2)                AS avg_csat,
       ROUND(AVG(COALESCE(csat, 0)), 2)   AS avg_csat_if_null_were_zero
FROM support_tickets;

-- name: invoice_status_totals
SELECT status,
       COUNT(*)                     AS n_invoices,
       COUNT(DISTINCT customer_id)  AS n_customers,
       SUM(amount_cents)            AS total_cents
FROM invoices
GROUP BY status
ORDER BY total_cents DESC;
