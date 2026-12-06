-- 03 Joins, anti-joins and the fan-out trap. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: active_subscription_plans
-- customer, plan, seats for active subscriptions, ORDER BY customer
SELECT 1 WHERE 0;

-- name: billing_tickets
-- ticket_id, customer, opened_by (email or NULL) for billing tickets, ORDER BY ticket_id
SELECT 1 WHERE 0;

-- name: customers_without_subscriptions
-- customer_id, name of customers that never subscribed, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: users_without_events
-- user_id, email of users with no events, ORDER BY user_id
SELECT 1 WHERE 0;

-- name: customer_billing_and_support
-- customer_id, invoiced_cents, n_tickets for EVERY customer (0 when none), ORDER BY customer_id
SELECT 1 WHERE 0;
