-- name: indexes
CREATE INDEX idx_events_user          ON events (user_id);
CREATE INDEX idx_invoices_issued_at   ON invoices (issued_at);
CREATE INDEX idx_invoices_cust_status ON invoices (customer_id, status, due_at);
CREATE INDEX idx_payments_invoice_cov ON payments (invoice_id, paid_at, amount_cents);
CREATE INDEX idx_users_email_norm     ON users (lower(trim(email)));

-- name: user_events
SELECT event_id, event_type, occurred_at
FROM events
WHERE user_id = :user_id
ORDER BY event_id;

-- name: invoices_issued_in_month
SELECT invoice_id, customer_id, amount_cents
FROM invoices
WHERE issued_at >= :month_start AND issued_at < date(:month_start, '+1 month')
ORDER BY invoice_id;

-- name: open_invoices_for_customer
SELECT invoice_id, due_at, amount_cents
FROM invoices
WHERE customer_id = :customer_id AND status = 'open'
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
