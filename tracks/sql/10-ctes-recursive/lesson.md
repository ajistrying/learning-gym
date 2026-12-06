# CTEs and recursive CTEs: date spines, streaks, hierarchies

## CTEs: name your steps
`WITH name AS (SELECT ...)` defines a temporary named result you can use in the rest of the query.
It's how you turn a 40-line nested query into readable steps:

```sql
WITH active_days AS (...),      -- step 1
     islands     AS (... FROM active_days ...)  -- step 2
SELECT ... FROM islands ...;    -- answer
```

In an interview, CTEs let you build and check the answer one layer at a time, out loud.

## Recursive CTEs
`WITH RECURSIVE` lets a CTE refer to itself. It has an **anchor** (the starting rows) and a
**recursive step** joined with `UNION ALL`. The database runs the step on the rows produced last
time, until it produces nothing:

```sql
WITH RECURSIVE n(x) AS (
  SELECT 1                          -- anchor
  UNION ALL
  SELECT x + 1 FROM n WHERE x < 5   -- step; stops when WHERE is false
)
SELECT x FROM n;                    -- 1, 2, 3, 4, 5
```

Three classic uses:

**1. Date spine.** Generate every day (or month) in a range, then `LEFT JOIN` the facts onto it so
days with no activity appear as 0 instead of vanishing. Charts and moving averages need this.

**2. Gaps and islands** (not recursive, but always asked next to it). Consecutive days for one
customer:

| day (as a number) | rn | day - rn |
|---|---|---|
| 1 (05-01) | 1 | **0** |
| 2 (05-02) | 2 | **0** |
| 3 (05-03) | 3 | **0** |
| 7 (05-07) | 4 | **3** (new island after the gap) |

Both the date and the row number go up by 1 inside a streak, so their difference is constant;
`GROUP BY` it to get one row per streak.

**3. Hierarchies.** Org charts, account parents, folder trees, bill of materials: start at the
root, join children each step, carry `depth` and a `path` along.

```
Kestrel Robotics (3)
├── Ferro Steelworks (9)
│   └── Cobalt Mining (21)
│       └── Sprocket Works (26)
└── Vireo Biotech (16)
    └── Polaris Grid (29)
Bluebird Clinics (2)
└── Mosaic Health (10)
```

## The data
`seed.sql` (read-only) plus a small table the **tests** create after loading it:

```sql
account_parents(customer_id PRIMARY KEY, parent_customer_id)   -- the tree above
```

"Active day" for a customer means at least one event by one of its users on that date
(`date(events.occurred_at)`; the timestamps mix `T` and space). Events from anonymous users
(`user_id` NULL) or from users that no longer exist don't count: join `users`.

## Your task (`exercise.sql`)
1. `june_daily_active_customers`: every day from `'2025-06-01'` to `'2025-06-30'` (30 rows, days
   with no activity included as 0): `day, active_customers` (distinct customers active that day).
   `ORDER BY day`.
2. `active_streaks`: runs of **3 or more** consecutive active days per customer:
   `customer_id, streak_start, streak_end, days`. `ORDER BY days DESC, customer_id, streak_start`.
3. `account_tree` (param `:root_customer_id`): the root and all its descendants at any depth:
   `customer_id, depth` (root = 0), `path` (customer names from the root joined with `' > '`, e.g.
   `'Kestrel Robotics > Vireo Biotech'`). `ORDER BY path`. The tests add a 5th level later, so
   don't hard-code the depth.
4. `tree_mrr_rollup` (param `:root_customer_id`): one row, `accounts` (number of customers in the
   tree, root included) and `total_mrr_cents` (sum of `mrr_cents` of their subscriptions with
   status `'active'` or `'past_due'`; 0 if none).

## Interview tips
- Start with the CTE that gets the grain right (one row per customer per day), `SELECT` from it,
  check it, then add the next layer.
- Always put a termination condition in recursive CTEs, and mention cycles: real hierarchy data
  has them (a bad import makes A the parent of B and B of A). Guard with a depth limit or a
  `path NOT LIKE '%' || name || '%'` check.
- For gaps and islands, deduplicate first (`DISTINCT customer, day`), or duplicate days break the
  arithmetic.

## SQLite vs Postgres
- Postgres has `generate_series('2025-06-01'::date, '2025-06-30', '1 day')` for spines, so the
  recursive CTE is mostly needed in SQLite, MySQL and some warehouses.
- Postgres 14+ has `SEARCH DEPTH FIRST BY ... SET ord` and `CYCLE id SET is_cycle USING path` clauses
  for recursive CTEs. In SQLite you build the path and the checks yourself.
- In Postgres, `date - integer` works on `date` values; in SQLite use `julianday()` or
  `date(day, '-3 days')`.

## How this connects
The gaps-and-islands trick uses 08's `ROW_NUMBER`. The month spine is reused in 12 to compute MRR
for every month, including months where nothing changed. Exercise 04's subqueries are the
non-recursive ancestors of CTEs.
