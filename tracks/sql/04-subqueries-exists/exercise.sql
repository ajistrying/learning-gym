-- 04 Subqueries, EXISTS and IN. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: above_average_invoices
-- invoice_id, customer_id, amount_cents above the average invoice, ORDER BY amount_cents DESC, invoice_id
SELECT 1 WHERE 0;

-- name: customers_with_open_invoices
-- customer_id, name of customers with at least one open invoice, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: users_who_never_opened_a_ticket
-- user_id of users who never opened a ticket, ORDER BY user_id
SELECT 1 WHERE 0;

-- name: latest_subscription
-- customer_id, subscription_id, plan_id, status of each customer's most recent subscription, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: german_customer_ticket_counts
-- name, n_tickets for customers in country 'DE' (0 when none), ORDER BY name
SELECT 1 WHERE 0;

-- name: customers_on_enterprise_plans
-- customer_id, name of customers that have ever had an Enterprise subscription, ORDER BY customer_id
SELECT 1 WHERE 0;
