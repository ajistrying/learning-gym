# Reading query plans: indexes and sargable predicates

## What an index is
An index is a separate sorted copy of some columns plus a pointer (the rowid) back to the table
row, stored as a B-tree. Because it's sorted, the database can **seek** to a value in O(log n)
and read neighbours in order, instead of reading the whole table.

```
index on invoices(customer_id, status, due_at)       table invoices (rowid order)
(6, 'open', '2025-05-01') -> rowid 34                 rowid 1: customer 1, paid ...
(6, 'open', '2025-05-31') -> rowid 35                 ...
(6, 'open', '2025-07-01') -> rowid 36                 rowid 34: customer 6, open ...
(6, 'paid', '2025-01-31') -> rowid 31
```

## Reading EXPLAIN QUERY PLAN
Prefix any query with `EXPLAIN QUERY PLAN` (SQLite) to see what it will do:

| Plan line | Meaning |
|---|---|
| `SCAN invoices` | read every row (fine for tiny tables, bad for big ones) |
| `SEARCH invoices USING INDEX idx (customer_id=? AND status=?)` | seek into an index on those columns |
| `SEARCH payments USING COVERING INDEX idx (invoice_id=?)` | the index has every column needed: the table isn't touched |
| `USE TEMP B-TREE FOR ORDER BY` | an extra sort step after fetching |

## Composite indexes and the leftmost prefix
An index on `(customer_id, status, due_at)` is sorted by customer, then status within customer,
then due date. It serves:

- `WHERE customer_id = ?` (prefix)
- `WHERE customer_id = ? AND status = ?` (longer prefix)
- `WHERE customer_id = ? AND status = ? ORDER BY due_at` (rows already come out sorted: no temp B-tree)

It does **not** serve `WHERE status = ?` alone: open invoices are scattered across every customer.
Rule of thumb: equality columns first, then the range or `ORDER BY` column.

## Sargable predicates
A predicate is **sargable** (Search ARGument ABLE) when the indexed column appears bare on one side.
Wrapping the column in a function hides it from the index:

| Not sargable | Sargable rewrite |
|---|---|
| `strftime('%Y-%m', issued_at) = '2025-06'` | `issued_at >= '2025-06-01' AND issued_at < '2025-07-01'` |
| `lower(status) = 'open'` | `status = 'open'` (if the data is clean) |
| `amount_cents / 100 > 50` | `amount_cents > 5000` |
| `lower(trim(email)) = ?` | keep it, and add an **expression index** on `lower(trim(email))` |

Half-open ranges (`>= start AND < next_start`) are the safe way to filter a period: no
off-by-one at `23:59:59`, and they work for dates and timestamps.

When you can't avoid the function (messy emails with stray spaces and capitals, as in this
dataset), index the expression itself. The query must use **exactly** the same expression.

## Your task (`exercise.sql`)
Every query already returns the right rows, and the tests check they still do. Make each one use
an index:

- Put your `CREATE INDEX` statements under `-- name: indexes` (they run once, after the seed).
- Rewrite predicates that hide the column. Keep the column list, parameters and `ORDER BY`.

The tests run `EXPLAIN QUERY PLAN` and require:

1. `user_events` (`:user_id`): `SEARCH events ... (user_id=?)`, no `SCAN events`, no temp B-tree.
   (Hint: an index entry already ends with the rowid, and `event_id` *is* the rowid.)
2. `invoices_issued_in_month` (`:month_start`, e.g. `'2025-06-01'`): a range search on
   `issued_at`, no `SCAN invoices`. Tested with June and February.
3. `open_invoices_for_customer` (`:customer_id`): `customer_id=? AND status=?` in the plan and no
   temp B-tree for the `ORDER BY due_at, invoice_id`.
4. `payments_for_invoice` (`:invoice_id`): a **covering** index, no temp B-tree.
5. `user_by_email` (`:email`, any spacing or case): `SEARCH users USING INDEX`, no `SCAN users`.

Check yourself in Python or the `sqlite3` CLI:

```sql
.read seed.sql
CREATE INDEX ...;
EXPLAIN QUERY PLAN SELECT ... WHERE customer_id = 6 AND status = 'open' ORDER BY due_at, invoice_id;
```

## Interview tips
- Read the plan before and after; say what changed ("SCAN became SEARCH on the composite index,
  and the sort disappeared because the index order matches").
- Don't index everything. Each index slows every write and uses disk. Justify each one by a query.
- On a 161-row table a full scan is actually fastest; plans matter at scale. Say so, and mention
  that real planners use statistics (`ANALYZE`) to choose.
- Low-selectivity columns (status with 3 values) rarely deserve a single-column index, but are
  useful as the second column of a composite one.

## SQLite vs Postgres
- Postgres: `EXPLAIN` shows the plan with cost estimates, `EXPLAIN ANALYZE` runs it and shows real
  times and row counts. Look for `Seq Scan` vs `Index Scan` / `Index Only Scan` / `Bitmap Heap Scan`.
- Postgres has `INCLUDE (...)` for covering indexes without widening the key, partial indexes
  (`WHERE status = 'open'`, SQLite has these too) and expression indexes (`ON users (lower(email))`).
- Postgres doesn't automatically index foreign key columns; neither does SQLite. Both index primary
  keys and `UNIQUE` constraints.
- SQLite plans can differ slightly by version; the tests only check the parts that are stable.

## How this connects
The same queries from the foundations module (01-05), now made fast. Exercise 14 designs a schema
whose indexes are chosen from the access patterns up front, and its tests use this same plan check.
