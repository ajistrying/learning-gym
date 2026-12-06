-- name: active_subscription_plans
SELECT c.name AS customer, p.name AS plan, s.seats
FROM subscriptions s
JOIN customers c ON c.customer_id = s.customer_id
JOIN plans p     ON p.plan_id = s.plan_id
WHERE s.status = 'active'
ORDER BY c.name;

-- name: billing_tickets
SELECT t.ticket_id, c.name AS customer, u.email AS opened_by
FROM support_tickets t
JOIN customers c ON c.customer_id = t.customer_id
LEFT JOIN users u ON u.user_id = t.opened_by_user_id
WHERE t.category = 'billing'
ORDER BY t.ticket_id;

-- name: customers_without_subscriptions
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN subscriptions s ON s.customer_id = c.customer_id
WHERE s.subscription_id IS NULL
ORDER BY c.customer_id;

-- name: users_without_events
SELECT u.user_id, u.email
FROM users u
WHERE NOT EXISTS (SELECT 1 FROM events e WHERE e.user_id = u.user_id)
ORDER BY u.user_id;

-- name: customer_billing_and_support
SELECT c.customer_id,
       COALESCE(i.invoiced_cents, 0) AS invoiced_cents,
       COALESCE(t.n_tickets, 0)      AS n_tickets
FROM customers c
LEFT JOIN (SELECT customer_id, SUM(amount_cents) AS invoiced_cents
           FROM invoices GROUP BY customer_id) i ON i.customer_id = c.customer_id
LEFT JOIN (SELECT customer_id, COUNT(*) AS n_tickets
           FROM support_tickets GROUP BY customer_id) t ON t.customer_id = c.customer_id
ORDER BY c.customer_id;
