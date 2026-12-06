# SELECT, filtering, sorting and NULL

The dataset for this whole track is **Lumen Analytics**, a made-up B2B SaaS. `seed.sql` creates it:
`customers`, `users`, `plans`, `subscriptions`, `invoices`, `payments`, `support_tickets`, `events`,
`account_flags` and a raw import table `raw_signups`. It is deliberately messy, like real customer
data: NULLs, emails that differ only by case, two timestamp spellings. "Today" is **2025-07-01**.
Open `seed.sql` and read the `CREATE TABLE` block first. You'll keep coming back to it.

## The shape of a query
```sql
SELECT customer_id, name        -- 5. pick columns
FROM customers                  -- 1. start from a table
WHERE country = 'US'            -- 2. keep rows where the condition is TRUE
ORDER BY name                   -- 6. sort
LIMIT 5;                        -- 7. cut
```
SQL is written in this order, but evaluated in roughly the numbered order (3 and 4 are `GROUP BY` /
`HAVING`, next exercise). That is why a column alias from `SELECT` can't be used in `WHERE` but can
in `ORDER BY`.

## NULL is "unknown", not a value
| customer_id | industry |
|---|---|
| 1 | Logistics |
| 11 | NULL |
| 13 | Software |

`NULL = NULL` is not true. Any comparison with NULL yields **UNKNOWN**, a third truth value, and
`WHERE` keeps only rows where the condition is **TRUE**.

| expression | result |
|---|---|
| `NULL = 'Software'` | UNKNOWN |
| `NULL <> 'Software'` | UNKNOWN (row dropped!) |
| `NOT (NULL = 'Software')` | UNKNOWN |
| `UNKNOWN OR TRUE` / `UNKNOWN AND FALSE` | TRUE / FALSE |
| `NULL IS NULL` | TRUE |
| `NULL IS NOT 'Software'` (SQLite) | TRUE |

So `WHERE industry <> 'Software'` silently drops customer 11. If "unknown" should count as "not
Software", write `industry <> 'Software' OR industry IS NULL`, or the null-safe comparison
`industry IS NOT 'Software'` (SQLite), `IS DISTINCT FROM` in standard SQL/Postgres.

`COALESCE(a, b, ...)` returns the first non-NULL argument: `COALESCE(role, 'member')`.

## Sorting is only deterministic if the key is unique
If two rows tie on the sort key, their order is undefined. Add a tie-breaker (usually the primary key)
whenever you use `LIMIT`. Also: timestamps here are TEXT, sometimes `2025-06-28T09:00:00`, sometimes
`2025-06-28 09:00:00`. Text comparison treats `T` > space, so normalize with `datetime(created_at)`
before sorting or comparing when spellings may mix.

## Your task (`exercise.sql`)
Write one `SELECT` under each `-- name:` line. Column names and order must match exactly (use `AS`).
1. `us_customers`: `customer_id, name` of customers whose `country` is `'US'`, `ORDER BY name`.
2. `customers_missing_industry`: `customer_id, name` where the industry is unknown, `ORDER BY customer_id`.
3. `not_software_customers`: `customer_id, name, industry` of every customer whose industry is not
   `'Software'`, **including unknown industries**, `ORDER BY customer_id`.
4. `kestrel_user_roles`: `user_id, email, role` for users of customer 3, with a NULL role shown as
   `'member'`, `ORDER BY user_id`.
5. `latest_users`: `user_id, email, created_at` of the 5 most recently created users, newest first,
   ties broken by `user_id` ascending.
6. `never_logged_in`: `user_id, full_name` of users whose `last_login_at` is NULL, `ORDER BY user_id`.

## Interview tips
- Say the NULL behaviour out loud: "this drops unknown industries, do we want that?" It's the most
  common silent bug in screening queries.
- Ask what "latest" means when there are ties, and add a tie-breaker without being asked.
- `SELECT *` is fine for exploring, never in a final answer: list the columns.

## Dialect notes (SQLite vs Postgres)
- Null-safe comparison: SQLite `a IS b` / `a IS NOT b`; Postgres `a IS [NOT] DISTINCT FROM b`.
- NULL sort position: SQLite and MySQL put NULLs **first** ascending; Postgres and Oracle put them **last**.
  Both support `NULLS FIRST` / `NULLS LAST` (SQLite since 3.30).
- String literals use single quotes everywhere; double quotes are identifiers (SQLite forgives misuse,
  Postgres won't).
- Postgres has real `timestamp` types, so the `T` vs space problem disappears once data is typed.

## How this connects
Every later exercise is a `SELECT` with more machinery bolted on. NULL comes back in **02** (aggregates
skip NULLs), **03** (`LEFT JOIN` invents NULLs), **04** (`NOT IN` with a NULL returns nothing) and
**06** (cleaning bad values into NULL on purpose). The tie-breaker habit is what makes window functions
like `ROW_NUMBER()` in the Analytics module deterministic.
