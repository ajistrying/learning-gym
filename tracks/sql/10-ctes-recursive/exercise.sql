-- 10 CTEs and recursive CTEs. Full spec in the lesson; data in seed.sql (read-only).
-- The tests also create account_parents(customer_id, parent_customer_id); see the lesson.
-- Keep each `-- name:` line; write one statement under it.

-- name: june_daily_active_customers
-- day, active_customers: every day 2025-06-01..2025-06-30 (zero days included), ORDER BY day
SELECT 1 WHERE 0;

-- name: active_streaks
-- customer_id, streak_start, streak_end, days: runs of 3+ consecutive active days
-- ORDER BY days DESC, customer_id, streak_start
SELECT 1 WHERE 0;

-- name: account_tree
-- param :root_customer_id -> customer_id, depth, path ('A > B > C'), ORDER BY path
SELECT 1 WHERE 0;

-- name: tree_mrr_rollup
-- param :root_customer_id -> accounts, total_mrr_cents (one row)
SELECT 1 WHERE 0;
