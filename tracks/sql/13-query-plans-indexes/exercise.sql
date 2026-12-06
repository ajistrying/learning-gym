-- 13 Reading query plans. Full spec in the lesson; data in seed.sql (read-only).
-- Every query below already returns the right rows. Make each one use an index:
-- add CREATE INDEX statements to the `indexes` block and rewrite predicates that hide columns from an index.
-- Check your work with:  EXPLAIN QUERY PLAN <query>;

-- name: indexes
-- one or more CREATE INDEX statements (run once, before the queries)

-- name: user_events
SELECT event_id, event_type, occurred_at
FROM events
WHERE user_id = :user_id
ORDER BY event_id;

-- name: invoices_issued_in_month
SELECT invoice_id, customer_id, amount_cents
FROM invoices
WHERE strftime('%Y-%m', issued_at) = substr(:month_start, 1, 7)
ORDER BY invoice_id;

-- name: open_invoices_for_customer
SELECT invoice_id, due_at, amount_cents
FROM invoices
WHERE customer_id = :customer_id AND lower(status) = 'open'
ORDER BY due_at, invoice_id;

-- name: payments_for_invoice
SELECT paid_at, amount_cents
FROM payments
WHERE invoice_id = :invoice_id
ORDER BY paid_at;

-- name: user_by_email
SELECT user_id, customer_id
FROM users
WHERE lower(trim(email)) = lower(trim(:email))
ORDER BY user_id;
