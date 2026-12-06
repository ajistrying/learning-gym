-- 01 SELECT, WHERE, ORDER BY, LIMIT and NULL. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: us_customers
-- customer_id, name of customers in country 'US', ORDER BY name
SELECT 1 WHERE 0;

-- name: customers_missing_industry
-- customer_id, name where industry is unknown, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: not_software_customers
-- customer_id, name, industry for every customer NOT in 'Software' (unknown counts as not Software), ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: kestrel_user_roles
-- user_id, email, role (NULL role shown as 'member') for customer_id 3, ORDER BY user_id
SELECT 1 WHERE 0;

-- name: latest_users
-- user_id, email, created_at of the 5 newest users; ties broken by user_id ascending
SELECT 1 WHERE 0;

-- name: never_logged_in
-- user_id, full_name of users who never logged in, ORDER BY user_id
SELECT 1 WHERE 0;
