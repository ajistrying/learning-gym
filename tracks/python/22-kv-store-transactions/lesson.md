# Design interview: key-value store with transactions

## The prompt
> "Implement an in-memory key-value database. It supports `set`, `get`, `delete`, and `count`, which
> returns how many keys hold a given value. Then add transactions: `begin`, `rollback`, `commit`,
> and they can nest."

This is one of the most common practical rounds. It looks easy; the grading is about the nesting
semantics and keeping `count` fast.

## Clarify first
- *What does `get` return for a missing key?* `None`. No exception.
- *Is deleting a missing key an error?* No, it's a no-op.
- *Does `commit` close only the innermost transaction?* No: it makes **every** open transaction
  permanent and closes them all.
- *Does `rollback` undo everything?* No: only the **innermost** open transaction.
- *What if there's no transaction?* `rollback` and `commit` raise an error.
- *How big can it get?* Big. `count` must be **O(1)**, so no scanning the data.

## Design sketch
```
data:   {"a": "10", "b": "10"}         the current, visible state
counts: {"10": 2}                      value -> number of keys holding it
undo:   [ {"a": "5"}, {"b": ABSENT} ]  one log per open transaction:
          outer         inner          key -> value before its first write in that txn
```
- Writes go straight to `data` (reads are trivially current). Each open transaction remembers the
  **original** value of every key it touches, the first time it touches it. A sentinel marks
  "the key didn't exist".
- `rollback` pops the innermost log and writes those originals back. `commit` just throws all logs
  away, because the data is already applied.
- Every mutation, including the rollback replay, goes through **one** private write method that
  updates `counts`. That's how the index can't drift.
- Alternative: a stack of overlay dicts (writes go to the top layer, `get` searches down). That
  works too, but keeping `count` O(1) is then much harder. Be ready to explain the trade-off.

## Your task (`exercise.py`)
Implement `KVStore()` (no constructor arguments). Keys and values are `str`.
1. `set(key: str, value: str) -> None`, `get(key: str) -> str | None` (`None` if missing),
   `delete(key: str) -> None` (no-op if missing).
2. `count(value: str) -> int`: the number of keys currently holding `value` (`0` if none). It must be
   **O(1)**: keep an index up to date on every change instead of scanning. (The tests check
   correctness; the O(1) requirement is checked in review.)
3. `begin() -> None` opens a transaction; transactions nest without limit.
4. `rollback() -> None` undoes every `set`/`delete` made since the matching `begin` (only the
   innermost transaction) and closes it. Outer transactions stay open.
5. `commit() -> None` makes all changes permanent and closes **all** open transactions.
6. `rollback()` or `commit()` with no open transaction raises `NoTransactionError` (given in the
   stub, a subclass of `RuntimeError`).
7. `count` and `get` always reflect the current state, inside and after transactions.

## Follow-ups an interviewer asks
- **Isolation.** Two clients each `begin`: does one see the other's uncommitted writes? Here, yes.
  Real databases give each transaction its own snapshot (MVCC) and detect write conflicts.
- **Durability.** Append every committed change to a write-ahead log and `fsync` it; replay on
  start-up. Periodic snapshots keep replay short.
- **Thread safety.** A global lock is correct and simple; per-key locks need care with deadlocks.
- **Memory for huge transactions.** The undo log only stores keys touched, not a copy of the
  database. Compare with copy-on-begin, which is O(n) per `begin`.
