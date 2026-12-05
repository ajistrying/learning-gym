# Writing tests: fakes vs mocks

**Why this exists.** Real services talk to databases, email providers and the clock. Tests can't
use the real ones, so you substitute *test doubles*. Picking the wrong double is the classic way
to write tests that pass while the code is broken, or fail on every harmless refactor. Interviewers
often ask exactly this: "would you mock that?"

**First principles**
- **Fake**: a small working implementation, e.g. an in-memory repository. You assert on its
  *state* afterwards ("this invoice is now stamped"). Good for collaborators that store things.
- **Mock**: a recorder of calls. You assert on the *interaction* ("send was called once with these
  arguments"). Good for outgoing side effects with nothing to read back: emails, payments, events.
- **Stub**: returns canned answers (a lambda clock returning a fixed `datetime` is one).
- `create_autospec(Notifier, instance=True)` builds a mock that only allows the real methods with
  the real signatures. A bare `Mock()` accepts typos.
- `mock.side_effect = fn` makes the mock call `fn` (and raise whatever it raises), which is how you
  simulate a failing dependency.
- Inject the clock and never let time leak in: every time-based rule becomes deterministic.

## Your task (`exercise.py`)
`impl.py` (read-only) has `ReminderService(repo, notifier, clock)` with one method,
`send_reminders()`. Its docstring is the spec. Complete the `FakeRepo` in the stub, then write at
least 5 tests covering:
1. an overdue invoice: exactly one send, with the exact recipient and message, and it gets stamped
   with the clock's time;
2. invoices that must be skipped (paid, not yet due);
3. the 7-day cooldown, on both sides of the boundary;
4. running twice in a row;
5. a notifier that fails for one customer.

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived.
