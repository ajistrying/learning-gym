# Legacy rescue: untangle a script into layers with one-way dependencies

**Why this exists.** Small internal tools grow into this: a "business rule" that prints and calls
`sys.exit`, validation that re-reads the file, date parsing (a command-line concern) called from
deep inside the rules. Nothing can be reused (a web form can't call `borrow` because `borrow`
exits the process) and nothing can be tested without a file and captured stdout. Interviewers use
this shape to check whether you can see layers in tangled code.

**First principles**
- **Layers by reason to change.** *Domain* holds the loan rules (changes when the library's
  policy changes). *Storage* holds the JSON format (changes when you move to SQLite). *Service*
  holds the use cases: load, apply a rule, save. *CLI* parses argv, prints and picks exit codes.
- **Dependencies point inward, one way.** `cli -> service -> domain` and `storage -> domain`. The
  domain imports nothing of yours. The service depends on a `LibraryStore` *protocol* (a port),
  not on `JsonLibraryStore`. Only the CLI, the composition root, names the concrete store.
- **Errors are values until the edge.** The domain raises `LoanError("no book 999")`. Only the CLI
  turns that into `print("error: ...")` and exit code 1. `sys.exit` in a rule makes the rule
  unusable anywhere else.
- **The clock is an input.** Domain and service take `today: date`. Only the CLI calls
  `date.today()` when `--date` is missing.
- **Return results, don't print them.** `borrow` returns a `Loan`, `return_book` returns a
  `Returned`. The CLI decides how to word them.
- **Keep the file format.** Real users have `library.json` files. The storage layer maps between
  that JSON and the domain's `Book`/`Library` objects. The characterization tests read the file
  back to check this.

## Your task (`exercise.py`)
One file, four sections. The tests parse the module with `ast` and check who references whom,
following private helpers (`_x`) transitively. Keep `DB_PATH`, `USAGE` and the exact CLI behaviour
(messages, exit codes 0/1/2, nothing saved on errors). Names per layer:

1. **domain** (uses nothing below; no `print`/`open`/`sys`/`os`/`json`/`Path`/`date.today`):
   `LoanError(Exception)`; dataclass `Book(title, borrower=None, due: date | None = None)`; dataclass
   `Library(books: dict[str, Book], members: dict[str, int])` (member -> unpaid fines in cents;
   both default to empty); frozen dataclasses `Loan(member, title, due)` and
   `Returned(member, title, days_late, fine)`;
   `borrow(library, isbn, member, today) -> Loan`, `return_book(library, isbn, today) -> Returned`.
   They mutate the library and raise `LoanError` with the legacy message (without `"error: "`).
2. **storage** (may use domain): `JsonLibraryStore(path)` with `load() -> Library` (missing file:
   empty library) and `save(library)`, same JSON shape as legacy.
3. **service** (may use domain; no I/O): `LibraryStore(Protocol)` with `load`/`save`;
   `LibraryService(store)` with `borrow(isbn, member, today) -> Loan` and
   `return_book(isbn, today) -> Returned`, saving only when the rule succeeded.
4. **cli** (may use everything): `main(argv, store=None) -> int` (prints and *returns* the exit
   code). When `store` is `None` it uses `JsonLibraryStore(DB_PATH)`, reading `DB_PATH` at call
   time.
5. **New requirement:** `renew`. Domain `renew(library, isbn, today) -> Loan` sets the due date to
   `today + 14 days`. Not on loan: `"<isbn> is not on loan"`. Past due:
   `"<title> is overdue since <due>, return it first"` (due today is fine). Add
   `LibraryService.renew(isbn, today)`, a CLI command `renew ISBN [--date D]` printing
   `"<member> renewed <title>, due <date>"`, and mention `renew ISBN` in `USAGE`.

## How this connects
- **31-ports-and-adapters**: `LibraryStore` is the port, `JsonLibraryStore` the adapter, `main`
  the composition root.
- **20-capstone-expense-cli** built a layered CLI from scratch. This is the reverse trip.
- **50-legacy-hidden-dependencies**: the same reflexes (inject the clock, keep I/O at the edge),
  applied to a whole module.
