# Capstone: an expense tracker CLI, wired properly

**Why this exists.** Everything in this track comes together here: a pure domain (`domain.py`, the
reference from the previous lesson, already in your folder), a storage Protocol with two
implementations, and a thin CLI that wires them. You test it the way a user uses it: run commands,
read output.

**First principles**
- **Layers**: `domain.py` (rules, no I/O) <- repositories (storage) <- `main` (parse args, call domain,
  print). Each layer only imports inward.
- **Composition root**: `main(argv=None, *, repo=None, today=date.today) -> int` is the single place
  where real dependencies are chosen. Passing `argv` (instead of reading `sys.argv`), a repository
  and a clock makes the whole CLI testable in-process with `capsys` and `tmp_path`.
- **Return exit codes, don't call `sys.exit` deep inside.** Domain errors (`ValueError`) are caught
  once at the boundary, printed to stderr as `error: ...`, and turned into exit code 1.
- argparse **subcommands** (`add_subparsers(dest="command", required=True)`) give each command its
  own arguments.

**Arjan's angle:** a good small app is mostly boring, well-named functions. Keep `main` short and
obvious; push every decision into the domain where it is tested with plain values.

## Your task (`exercise.py`)
1. `ExpenseRepository(Protocol)`: `add(expense) -> None`, `all() -> list[Expense]`, `next_id() -> int`
   (1 for an empty store, else max id + 1).
2. `InMemoryExpenseRepository()` and `JsonExpenseRepository(path)` (missing file = empty; store a
   list of objects keyed by the `Expense` field names (`asdict`), with `spent_on` as ISO text; new instances on the same path see the data).
3. `main(argv=None, *, repo=None, today=date.today) -> int`. Global option `--db PATH` (default
   `expenses.json`) picks a `JsonExpenseRepository` when `repo` is not injected. Commands:
   - `add AMOUNT CATEGORY [DESCRIPTION] [--date YYYY-MM-DD]` (default date `today()`). Prints
     `Added #1: 12.50 food (lunch)`, or `Added #1: 12.50 food` without a description.
   - `list [--category C]` (`C` matched case-insensitively, like stored categories): one line per expense `#1 2026-03-05 food 12.50 lunch` (no trailing
     space without description), in id order; `No expenses.` when nothing matches.
   - `summary [--month YYYY-MM]`: one `category: amount` line per category (sorted), then
     `total: amount`; `No expenses.` when nothing matches.
   - Returns 0 on success. A `ValueError` prints `error: <message>` to **stderr** and returns 1.
