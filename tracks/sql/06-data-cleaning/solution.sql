-- name: clean_signups
SELECT signup_id,
       lower(trim(email)) AS email,
       CASE
         WHEN signed_up_at GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*'
           THEN substr(signed_up_at, 1, 10)
         WHEN signed_up_at GLOB '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'
           THEN substr(signed_up_at, 7, 4) || '-' || substr(signed_up_at, 1, 2) || '-' || substr(signed_up_at, 4, 2)
       END AS signup_date,
       CASE
         WHEN trim(seats) GLOB '[0-9]*' AND CAST(trim(seats) AS REAL) > 0
           THEN CAST(CAST(trim(seats) AS REAL) AS INTEGER)
       END AS seats,
       COALESCE(lower(trim(source)), 'unknown') AS source
FROM raw_signups
ORDER BY signup_id;

-- name: duplicate_user_emails
SELECT lower(trim(email)) AS email, COUNT(*) AS n_rows
FROM users
WHERE email IS NOT NULL
GROUP BY lower(trim(email))
HAVING COUNT(*) > 1
ORDER BY email;

-- name: dedupe_users
SELECT u.user_id, lower(trim(u.email)) AS email, u.created_at
FROM users u
WHERE u.email IS NOT NULL
  AND NOT EXISTS (
    SELECT 1 FROM users newer
    WHERE lower(trim(newer.email)) = lower(trim(u.email))
      AND (datetime(newer.created_at) > datetime(u.created_at)
           OR (datetime(newer.created_at) = datetime(u.created_at) AND newer.user_id > u.user_id)))
ORDER BY email;

-- name: signups_already_users
SELECT lower(trim(email)) AS email FROM raw_signups WHERE email IS NOT NULL
INTERSECT
SELECT lower(trim(email)) FROM users WHERE email IS NOT NULL
ORDER BY email;

-- name: contact_email_counts
SELECT
  (SELECT COUNT(*) FROM (SELECT lower(trim(email)) FROM users WHERE email IS NOT NULL
                         UNION ALL
                         SELECT lower(trim(email)) FROM raw_signups WHERE email IS NOT NULL)) AS n_union_all,
  (SELECT COUNT(*) FROM (SELECT lower(trim(email)) FROM users WHERE email IS NOT NULL
                         UNION
                         SELECT lower(trim(email)) FROM raw_signups WHERE email IS NOT NULL)) AS n_union;
