# Layered app, part 1: a pure domain core

**Why this exists.** Small apps rot when rules ("amounts must be positive", "categories are
case-insensitive") are scattered across argument parsing, file handling and printing. A **layered**
design keeps those rules in one place, the *domain core*, which knows nothing about the CLI or the
disk. This lesson builds that core for an expense tracker; the next one wires a CLI and storage
around it.

**First principles**
- **Dependencies point inward.** Interface (CLI) -> application wiring -> domain. The domain imports
  only the standard library. It can be tested with plain values in milliseconds.
- **Make invalid states unrepresentable**: a frozen `Expense` validates itself in `__post_init__`.
  Normalising a field on a frozen dataclass needs `object.__setattr__(self, "field", value)`.
- **Money is not a float.** Store integer cents. Parse user input with `decimal.Decimal`, which
  is exact, and reject more than two decimal places instead of silently rounding.
- Queries over expenses (totals, grouping, filtering) are **pure functions** over an iterable.
  No storage, no printing.
- Parsing and formatting of domain values (`"12.50"` <-> `1250`) belong here too, because they
  encode domain rules.

**Arjan's angle:** start from the domain, not the framework. Get the core right and boring;
the CLI, web API or GUI is then a thin shell you can replace.

## Your task (`exercise.py`)
1. `Expense`: frozen dataclass `id: int`, `amount: int` (cents), `category: str`, `spent_on: date`,
   `description: str = ""`. `amount <= 0` or a blank category -> `ValueError`. Normalise category
   to stripped lowercase and strip the description.
2. `parse_amount(text: str) -> int`: `"12.5"` -> `1250`, `" 3 "` -> `300`. Non-numbers, `<= 0`,
   or more than 2 decimals -> `ValueError`. Careful: `Decimal` happily parses `"nan"` and
   `"inf"` (and comparing a NaN raises `InvalidOperation`, not `ValueError`); reject them too
   (`Decimal.is_finite()`).
3. `format_amount(cents: int) -> str`: `1250` -> `"12.50"`, `5` -> `"0.05"`.
4. `parse_month(text: str) -> tuple[int, int]`: `"2026-03"` -> `(2026, 3)`; invalid -> `ValueError`.
5. `total(expenses) -> int`; `by_category(expenses) -> dict[str, int]` (keys sorted);
   `in_month(expenses, year, month) -> list[Expense]`.
