-- 02 Aggregates, GROUP BY and HAVING. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: users_per_customer
-- customer_id, n_users, n_with_email, n_with_role, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: payments_by_method
-- method, n_payments, net_cents (refunds included), ORDER BY method
SELECT 1 WHERE 0;

-- name: plan_history
-- customer_id, n_subscriptions, n_distinct_plans for customers with more than one subscription, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: busy_customers
-- customer_id, n_tickets for customers with at least 4 tickets, ORDER BY n_tickets DESC, customer_id
SELECT 1 WHERE 0;

-- name: csat_summary
-- one row: n_tickets, n_rated, avg_csat, avg_csat_if_null_were_zero (both averages rounded to 2 decimals)
SELECT 1 WHERE 0;

-- name: invoice_status_totals
-- status, n_invoices, n_customers, total_cents, ORDER BY total_cents DESC
SELECT 1 WHERE 0;
