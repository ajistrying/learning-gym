-- 12 SaaS metrics interview set. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it (CTEs are fine).

-- name: mrr_by_month
-- month ('YYYY-MM', 2024-07..2025-06), mrr_cents, paying_customers, ORDER BY month
SELECT 1 WHERE 0;

-- name: mrr_movements
-- month (2024-07..2025-06), new_cents, expansion_cents, contraction_cents, churned_cents, reactivation_cents
SELECT 1 WHERE 0;

-- name: net_revenue_retention
-- params :start_month, :end_month ('YYYY-MM-01')
-- start_customers, start_mrr_cents, end_mrr_cents, nrr_pct, grr_pct (1 decimal)
SELECT 1 WHERE 0;

-- name: reactivated_customers
-- customer_id, name, churned_on, reactivated_on, days_away, ORDER BY reactivated_on, customer_id
SELECT 1 WHERE 0;
