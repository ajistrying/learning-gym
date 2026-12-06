-- 05 CASE, conditional aggregation, string and date functions. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: tickets_by_priority
-- priority (normalized; NULL -> 'unset'), n_tickets, ORDER BY priority
SELECT 1 WHERE 0;

-- name: ticket_priority_pivot
-- customer_id, n_low, n_normal, n_high, n_urgent, n_unset, ORDER BY customer_id
SELECT 1 WHERE 0;

-- name: open_invoice_aging
-- invoice_id, days_overdue, bucket for open invoices as of 2025-07-01, ORDER BY invoice_id
SELECT 1 WHERE 0;

-- name: new_users_by_month
-- month ('YYYY-MM'), n_users for users created in 2025, ORDER BY month
SELECT 1 WHERE 0;

-- name: top_email_domains
-- domain, n_users: top 5 email domains, ORDER BY n_users DESC, domain
SELECT 1 WHERE 0;

-- name: ticket_resolution_hours
-- ticket_id, hours_to_close, sla for customer 3's tickets, ORDER BY ticket_id
SELECT 1 WHERE 0;
