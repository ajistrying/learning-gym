-- name: above_average_invoices
SELECT invoice_id, customer_id, amount_cents
FROM invoices
WHERE amount_cents > (SELECT AVG(amount_cents) FROM invoices)
ORDER BY amount_cents DESC, invoice_id;

-- name: customers_with_open_invoices
SELECT c.customer_id, c.name
FROM customers c
WHERE EXISTS (SELECT 1 FROM invoices i
              WHERE i.customer_id = c.customer_id AND i.status = 'open')
ORDER BY c.customer_id;

-- name: users_who_never_opened_a_ticket
SELECT u.user_id
FROM users u
WHERE NOT EXISTS (SELECT 1 FROM support_tickets t
                  WHERE t.opened_by_user_id = u.user_id)
ORDER BY u.user_id;

-- name: latest_subscription
SELECT s.customer_id, s.subscription_id, s.plan_id, s.status
FROM subscriptions s
WHERE s.started_at = (SELECT MAX(s2.started_at) FROM subscriptions s2
                      WHERE s2.customer_id = s.customer_id)
ORDER BY s.customer_id;

-- name: german_customer_ticket_counts
SELECT c.name,
       (SELECT COUNT(*) FROM support_tickets t WHERE t.customer_id = c.customer_id) AS n_tickets
FROM customers c
WHERE c.country = 'DE'
ORDER BY c.name;

-- name: customers_on_enterprise_plans
SELECT customer_id, name
FROM customers
WHERE customer_id IN (SELECT customer_id FROM subscriptions
                      WHERE plan_id = (SELECT plan_id FROM plans WHERE name = 'Enterprise'))
ORDER BY customer_id;
