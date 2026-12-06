-- name: us_customers
SELECT customer_id, name
FROM customers
WHERE country = 'US'
ORDER BY name;

-- name: customers_missing_industry
SELECT customer_id, name
FROM customers
WHERE industry IS NULL
ORDER BY customer_id;

-- name: not_software_customers
SELECT customer_id, name, industry
FROM customers
WHERE industry IS NOT 'Software'      -- same as: industry <> 'Software' OR industry IS NULL
ORDER BY customer_id;

-- name: kestrel_user_roles
SELECT user_id, email, COALESCE(role, 'member') AS role
FROM users
WHERE customer_id = 3
ORDER BY user_id;

-- name: latest_users
SELECT user_id, email, created_at
FROM users
ORDER BY datetime(created_at) DESC, user_id
LIMIT 5;

-- name: never_logged_in
SELECT user_id, full_name
FROM users
WHERE last_login_at IS NULL
ORDER BY user_id;
