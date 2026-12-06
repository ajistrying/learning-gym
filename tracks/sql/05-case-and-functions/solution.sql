-- name: tickets_by_priority
SELECT COALESCE(lower(trim(priority)), 'unset') AS priority, COUNT(*) AS n_tickets
FROM support_tickets
GROUP BY 1
ORDER BY 1;

-- name: ticket_priority_pivot
SELECT customer_id,
       SUM(CASE WHEN lower(trim(priority)) = 'low'    THEN 1 ELSE 0 END) AS n_low,
       SUM(CASE WHEN lower(trim(priority)) = 'normal' THEN 1 ELSE 0 END) AS n_normal,
       SUM(CASE WHEN lower(trim(priority)) = 'high'   THEN 1 ELSE 0 END) AS n_high,
       SUM(CASE WHEN lower(trim(priority)) = 'urgent' THEN 1 ELSE 0 END) AS n_urgent,
       SUM(CASE WHEN priority IS NULL                 THEN 1 ELSE 0 END) AS n_unset
FROM support_tickets
GROUP BY customer_id
ORDER BY customer_id;

-- name: open_invoice_aging
SELECT invoice_id,
       CAST(julianday('2025-07-01') - julianday(due_at) AS INTEGER) AS days_overdue,
       CASE
         WHEN julianday('2025-07-01') - julianday(due_at) <= 0  THEN 'not due'
         WHEN julianday('2025-07-01') - julianday(due_at) <= 30 THEN '1-30'
         WHEN julianday('2025-07-01') - julianday(due_at) <= 60 THEN '31-60'
         ELSE '61+'
       END AS bucket
FROM invoices
WHERE status = 'open'
ORDER BY invoice_id;

-- name: new_users_by_month
SELECT strftime('%Y-%m', created_at) AS month, COUNT(*) AS n_users
FROM users
WHERE created_at >= '2025-01-01'
GROUP BY month
ORDER BY month;

-- name: top_email_domains
SELECT lower(trim(substr(email, instr(email, '@') + 1))) AS domain, COUNT(*) AS n_users
FROM users
WHERE email IS NOT NULL
GROUP BY domain
ORDER BY n_users DESC, domain
LIMIT 5;

-- name: ticket_resolution_hours
SELECT ticket_id,
       ROUND((julianday(closed_at) - julianday(opened_at)) * 24, 1) AS hours_to_close,
       CASE WHEN closed_at IS NULL THEN 'open'
            WHEN (julianday(closed_at) - julianday(opened_at)) * 24 <= 72 THEN 'within_sla'
            ELSE 'breached' END AS sla
FROM support_tickets
WHERE customer_id = 3
ORDER BY ticket_id;
