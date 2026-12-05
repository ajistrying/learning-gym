# Legacy rescue: make an untestable service testable

**Why this exists.** "Add a feature to this service, and write tests for it" is a classic job task,
and the service usually fights back: it grabs a database singleton, reads the wall clock and builds
a network client in the middle of a method. You can't call it in a test without patching globals,
and patched tests break the moment someone renames an import.

**First principles**
- A **hidden dependency** is anything a function uses that its caller can't see or replace:
  `Database.get()`, `datetime.now()`, `os.environ`, a client constructed inline. The signature
  says "no inputs" while the behaviour depends on the database, the date and the network.
- A **seam** (Michael Feathers) is a place where you can change behaviour without editing the code
  there. Monkeypatching is a seam of last resort. A constructor parameter is a seam you design in.
- **Pin behaviour first.** `test_exercise.py` already characterizes the job by patching the three
  globals (look at the `legacy_world` fixture: that's what testing legacy code feels like). Keep
  those tests green the whole time.
- **Inject, don't fetch.** The service receives an `InvoiceStore`, a `Mailer` and a clock
  (`today: Callable[[], date]`). Protocols describe only what the service uses, so a ten-line fake
  satisfies them.
- **Composition root.** One function builds the real objects and wires them together. It's the only
  place that names `Database`, `HttpEmailClient`, `os.environ` and `datetime.now`. The cron entry
  point calls it, so production behaviour doesn't change.
- **Extract the pure decision.** "Which reminder does this invoice get today?" needs no I/O at all.
  As a pure function it's testable in one line per rule.

## Your task (`exercise.py`)
`infra.py` is read-only. Keep `FINANCE` and `run_nightly_reminders()` (same behaviour, now via the
composition root). Add:

1. `InvoiceStore(Protocol)`: `unpaid_invoices() -> list[dict]`, `mark_reminded(invoice_id, when)`.
   `Mailer(Protocol)`: `send(to, subject, body)`.
2. `Reminder`: frozen dataclass `to: str, subject: str, body: str`.
3. `reminder_for(invoice: dict, today: date) -> Reminder | None`: pure, same rules and text as the
   legacy loop (no email, disputed, not yet late, reminded under 7 days ago: `None`).
4. `ReminderService(invoices, mailer, today, holidays=frozenset())` (parameters in that order,
   stored as attributes with the same names). `send_reminders() -> int` behaves like legacy. The class
   source must not mention `Database`, `HttpEmailClient`, `datetime.now`, `date.today` or
   `os.environ`.
5. `build_reminder_service() -> ReminderService`: wires `Database.get()`, an `HttpEmailClient`
   with the `MAIL_API_KEY` env var (default `"dev-key"`) and a clock that calls
   `datetime.now().date()` (the characterization tests freeze time by patching `exercise.datetime`).
6. **New requirement:** no reminders on a date in `holidays` (same as weekends: return 0, send
   nothing, not even the finance summary).

## How this connects
- **12-dependency-injection** did DI on fresh code; this is the same move under fire, on code that
  already works and has no tests.
- **31-ports-and-adapters**: `InvoiceStore` and `Mailer` are ports, `infra.py` holds the adapters,
  `build_reminder_service` is the composition root.
- **71-fakes-vs-mocks**: the fakes here record state; compare with the `monkeypatch` version.
