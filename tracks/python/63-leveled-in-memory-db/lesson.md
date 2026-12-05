# Leveled interview: in-memory database

## The format
Many companies now give a **progressive** coding assessment: one practical spec delivered in 4
levels, ~90 minutes in total. You only see the next level once the current one passes, so the code
you write at level 1 is the code you must extend at level 4. Here you see every level up front;
practise it the real way anyway: make level 1 pass, then read level 2. `gym check` stops at the
first failing level (`TestLevel1` .. `TestLevel4`).

Grading is mostly the hidden tests, so precision matters more than polish: read the return types,
the sort orders and the boundaries twice.

## The spec
Implement `InMemoryDB()`. The database holds **records** (by `key`), each holding **fields** with
string values. Every method takes the current `timestamp: int` as its first argument. Timestamps
never decrease between calls. Levels 1-2 may ignore them.

### Level 1: basic operations (~15 min)
- `set(timestamp, key, field, value) -> None`: create or overwrite the field.
- `get(timestamp, key, field) -> str | None`: `None` if the record or field doesn't exist.
- `delete(timestamp, key, field) -> bool`: `True` if the field existed and was removed, else `False`.

### Level 2: scans (~15 min)
- `scan(timestamp, key) -> list[str]`: every field of the record formatted as `"field(value)"`,
  **sorted by field name** (plain string order). `[]` for a missing or empty record.
- `scan_by_prefix(timestamp, key, prefix) -> list[str]`: same format and order, only fields whose
  name starts with `prefix`. An empty prefix matches everything.

### Level 3: TTL (~20 min)
- `set_with_ttl(timestamp, key, field, value, ttl) -> None`: like `set`, but the field exists only
  in the half-open interval **`[timestamp, timestamp + ttl)`**. At exactly `timestamp + ttl` it is
  gone.
- An expired field behaves as if it was never there: `get` returns `None`, `delete` returns `False`,
  scans skip it.
- A plain `set` on a field removes any TTL (the new value never expires). `set_with_ttl` on an
  existing field replaces both value and expiry.

### Level 4: backup and restore (~25 min)
- `backup(timestamp) -> int`: store a snapshot of the current live data. Returns the number of
  records that have **at least one live field**. Backups are snapshots: later writes don't change them.
- `restore(timestamp, timestamp_to_restore) -> bool`: replace the whole database with the **latest
  backup taken at or before** `timestamp_to_restore`. A field with a TTL keeps the time it had left at
  backup time, now counted from the restore's `timestamp`: a field with 5 ticks left, restored at
  `t=100`, expires at `t=105`. Fields without a TTL stay permanent. If no backup qualifies, return
  `False` and change nothing; otherwise `True`.

## Design for the later levels
- Pass `timestamp` through from level 1 even while you ignore it. Signatures that never change are
  the cheapest refactor.
- Store each field as a small value object (`value`, `expires_at`) from the start, not a bare string.
  Level 3 then changes one class instead of every method.
- Put "which fields are visible at time t" in **one** helper. `get`, `delete`, `scan` and `backup` all
  call it, so TTL works everywhere at once.
- Backups are taken in increasing timestamp order, so a list of times plus `bisect` finds "latest at
  or before" in O(log n).

## How this connects
- **22-kv-store-transactions** solves "undo" with an undo log; level 4 here uses whole snapshots.
  Compare the costs: snapshots are O(data) per backup, logs are O(changes).
- **21-rate-limiter** used the same half-open window `[t, t + ttl)`; boundary bugs are the most
  common hidden-test failure in these assessments.
- **18-repository**: the database's API hides the storage shape, which is why you can switch from
  `dict[str, str]` to `dict[str, Cell]` without the tests noticing.
- DSA: binary search over sorted timestamps (`bisect_right(...) - 1` = "last item <= x").
