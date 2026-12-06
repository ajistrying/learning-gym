-- 07 Writing data safely. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write the statement(s) under it.

-- name: enable_beta_reports
-- upsert beta_reports = 'on' (updated_at '2025-07-01 00:00:00') for customers 3, 7, 12
SELECT 1;

-- name: flag_at_risk_customers
-- upsert at_risk = 'yes' for every customer with 4+ tickets (one INSERT ... SELECT)
SELECT 1;

-- name: sync_list_prices
-- set mrr_cents to the plan's list price on active subscriptions; leave custom-priced plans alone
SELECT 1;

-- name: purge_orphan_events
-- delete events with no user or whose user no longer exists
SELECT 1;

-- name: move_seats
-- in one transaction: +5 seats on subscription 2, -5 seats on subscription 3
SELECT 1;
