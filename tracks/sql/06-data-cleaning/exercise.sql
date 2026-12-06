-- 06 Data cleaning. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it.

-- name: clean_signups
-- signup_id, email, signup_date, seats, source from raw_signups, cleaned, ORDER BY signup_id
SELECT 1 WHERE 0;

-- name: duplicate_user_emails
-- email (normalized), n_rows for emails that appear on more than one user, ORDER BY email
SELECT 1 WHERE 0;

-- name: dedupe_users
-- user_id, email (normalized), created_at: one row per normalized email, the newest, ORDER BY email
SELECT 1 WHERE 0;

-- name: signups_already_users
-- email (normalized) of signups whose email already belongs to a user, ORDER BY email
SELECT 1 WHERE 0;

-- name: contact_email_counts
-- one row: n_union_all, n_union over normalized non-NULL emails from users + raw_signups
SELECT 1 WHERE 0;
