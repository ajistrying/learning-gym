-- name: enable_beta_reports
INSERT INTO account_flags (customer_id, flag, value, updated_at)
VALUES (3, 'beta_reports', 'on', '2025-07-01 00:00:00'),
       (7, 'beta_reports', 'on', '2025-07-01 00:00:00'),
       (12, 'beta_reports', 'on', '2025-07-01 00:00:00')
ON CONFLICT (customer_id, flag) DO UPDATE
  SET value = excluded.value,
      updated_at = excluded.updated_at;

-- name: flag_at_risk_customers
INSERT INTO account_flags (customer_id, flag, value, updated_at)
SELECT customer_id, 'at_risk', 'yes', '2025-07-01 00:00:00'
FROM support_tickets
WHERE true                        -- avoids SQLite's parse ambiguity: without WHERE/GROUP BY, "ON" would read as a join
GROUP BY customer_id
HAVING COUNT(*) >= 4
ON CONFLICT (customer_id, flag) DO UPDATE
  SET value = excluded.value,
      updated_at = excluded.updated_at;

-- name: sync_list_prices
UPDATE subscriptions
SET mrr_cents = (SELECT p.monthly_price_cents FROM plans p WHERE p.plan_id = subscriptions.plan_id)
WHERE status = 'active'
  AND plan_id IN (SELECT plan_id FROM plans WHERE monthly_price_cents IS NOT NULL);

-- name: purge_orphan_events
DELETE FROM events
WHERE user_id IS NULL
   OR NOT EXISTS (SELECT 1 FROM users u WHERE u.user_id = events.user_id);

-- name: move_seats
BEGIN;
UPDATE subscriptions SET seats = seats + 5 WHERE subscription_id = 2;
UPDATE subscriptions SET seats = seats - 5 WHERE subscription_id = 3;
COMMIT;
