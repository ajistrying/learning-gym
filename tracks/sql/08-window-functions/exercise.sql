-- 08 Window functions: ranking and top-N per group. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it (CTEs are fine).

-- name: latest_subscription_per_customer
-- customer_id, subscription_id, plan_id, status: each customer's most recently started subscription
-- (ties on started_at -> higher subscription_id wins), ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: mrr_rank_within_plan
-- plan_name, customer_id, mrr_cents, mrr_rank (RANK), mrr_dense_rank (DENSE_RANK)
-- active subscriptions on plans 2 and 3 only, ranked by mrr_cents DESC within each plan
-- ORDER BY plan_name, mrr_rank, customer_id
SELECT 1 WHERE 0;

-- name: top2_customers_by_country
-- country (NULL -> 'unknown'), customer_id, net_paid_cents, rn
-- top 2 customers per country by net payments (refunds included), ties -> lower customer_id
-- ORDER BY country, rn
SELECT 1 WHERE 0;

-- name: june_invoice_share
-- invoice_id, customer_id, amount_cents, month_total_cents, pct_of_month (2 decimals)
-- non-void invoices issued in June 2025, ORDER BY amount_cents DESC, invoice_id
SELECT 1 WHERE 0;
