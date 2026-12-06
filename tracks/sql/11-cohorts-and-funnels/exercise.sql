-- 11 Cohort retention and funnels. Full spec in the lesson; data in seed.sql (read-only).
-- Keep each `-- name:` line; write one statement under it (CTEs are fine).

-- name: cohort_retention
-- cohort ('YYYY-Qn'), months_since (0, 3, 6, 12), eligible, retained, retention_pct (1 decimal)
-- ORDER BY cohort, months_since
SELECT 1 WHERE 0;

-- name: retention_matrix
-- cohort, m0, m3, m6, m12 (retention_pct; NULL when the cohort is too young), ORDER BY cohort
SELECT 1 WHERE 0;

-- name: activation_funnel
-- param :window_days -> logged_in, viewed_dashboard, created_report (one row)
SELECT 1 WHERE 0;
