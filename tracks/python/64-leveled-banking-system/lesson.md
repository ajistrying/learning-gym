# Leveled interview: banking system

## The format
A progressive assessment: one spec, 4 levels, ~90 minutes. In the real thing you see level 2 only
after level 1 passes. Here every level is visible; still build them in order. `gym check` stops at the
first failing level (`TestLevel1` .. `TestLevel4`).

## The spec
Implement `Bank()`. Every method takes the current `timestamp: int` first; timestamps never decrease
between calls. Amounts are positive ints.

### Level 1: accounts (~15 min)
- `create_account(timestamp, account_id) -> bool`: balance starts at 0. `False` if it already exists.
- `deposit(timestamp, account_id, amount) -> int | None`: the new balance; `None` for an unknown account.
- `transfer(timestamp, source_id, target_id, amount) -> int | None`: the **source's** new balance.
  `None` if either account is unknown, `source_id == target_id`, or the source has less than
  `amount` (transferring the whole balance is fine). A failed transfer changes nothing.

### Level 2: top spenders (~15 min)
- `top_spenders(timestamp, n) -> list[str]`: the `n` accounts with the highest **outgoing** total,
  formatted `"id(total)"`. Outgoing = successful transfers out, plus (level 3) executed payments.
  Deposits and incoming transfers don't count. Accounts that spent nothing appear with `(0)`.
- **Order:** total descending, ties by account id ascending. Fewer than `n` accounts: return them all.

### Level 3: scheduled payments (~25 min)
- `schedule_payment(timestamp, account_id, amount, delay) -> str | None`: a withdrawal that runs at
  `timestamp + delay`. Returns `"payment1"`, `"payment2"`, ... (one counter for the whole bank, counting
  every successful schedule). `None` for an unknown account.
- **Processing:** at the start of **every** method call, before doing anything else, run all pending
  payments due at or before that call's timestamp. Order: by due time, ties by creation order. A
  payment whose account has less than `amount` at that moment is **skipped** for good (no retry).
  An executed payment counts as outgoing for `top_spenders`.
- `cancel_payment(timestamp, account_id, payment_id) -> bool`: `True` if it was pending and belongs to
  `account_id`. `False` for unknown ids, another account's payment, or one that already ran or was
  skipped. Because processing happens first, cancelling at exactly the due time is too late.

### Level 4: merges and history (~30 min)
- `merge_accounts(timestamp, account_id_1, account_id_2) -> bool`: fold account 2 into account 1:
  balances add up, outgoing totals add up, and account 2's pending payments now belong to account 1
  (they must be cancelled via account 1). Account 2 stops existing (its id can be created again).
  `False` if the ids are equal or either is unknown.
- `get_balance(timestamp, account_id, time_at) -> int | None`: the balance the account had at
  `time_at` (`time_at <= timestamp`). `None` if the account did not exist at `time_at` (before it was
  created, or after it was merged away). A change at time `t` is visible at `t`. If several changes
  happened at the same `t`, the last one wins. A payment's change happens at its **due time**.

## Design for the later levels
- Funnel all processing through a `_process(timestamp)` call at the top of every public method from
  the moment level 3 appears. Forgetting it in one method is the classic level-3 bug.
- Funnel every balance change through one or two private helpers (`_withdraw`, `_record`). Then
  "outgoing totals" (level 2) and "balance history" (level 4) are each one extra line, not a hunt
  through every method.
- Pending payments are a priority queue keyed by `(due, sequence)`. Cancelling an item in the middle of
  a heap is awkward; mark the payment cancelled and skip it when popped (lazy deletion).
- Balance history per account id: parallel lists of times and balances, appended in time order, so
  `bisect_right(times, t) - 1` finds the balance in force at `t`.

## How this connects
- **23-task-scheduler** and DSA heaps: the same "run everything due before now" loop over a min-heap.
- **22-kv-store-transactions**: one private write method keeps an index (there `count`, here outgoing
  totals and history) correct by construction.
- **63-leveled-in-memory-db** used `bisect` over backup times; here it's per-account history. Martin
  Fowler calls this a *temporal property*: a value whose past you can ask about.
- **18-repository**: why the public API returns plain values: the grader only sees results, not objects.
