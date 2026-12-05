# Refactoring kata: flag arguments and long parameter lists

**Why this exists.** `export(rows, True, False, "amount", True, 3, ["name", "amount"])`. What does
the first `True` do? The second? Long parameter lists make every call site a puzzle, and boolean
**flag arguments** hide the fact that one function is really two. They also let callers build
nonsense combinations (`descending=True` with nothing to sort by) that each function has to check.

**First principles**
- **Remove flag argument**: a boolean that picks *which behaviour* runs (`as_csv`) means two
  functions share a name. Split them: `to_csv(...)` and `to_markdown(...)`. The call site now says
  what it does, and each function has only the code it needs.
- **Introduce parameter object**: parameters that always travel together (`columns`, `sort_by`,
  `descending`, `limit`) are a concept. Give it a name and a type: a frozen dataclass.
- A parameter object is a great home for **validation**: `__post_init__` rejects invalid combinations
  once, so every function that receives one can trust it.
- Shared steps (sorting and limiting) become one function both formats call, instead of duplicated
  code inside each branch.
- Not every boolean is a smell. `header` is a genuine option of the CSV format, not a mode switch.
  Keep it, but make it **keyword-only** (`*, header=True`) so call sites must spell it out.

**Arjan's angle:** he calls out long parameter lists and boolean flags in his code-smell videos, and
the fix he reaches for is exactly this: a dataclass for the options and separate functions for
separate behaviour.

## Your task (`exercise.py`)
Replace `export` (delete it) with:

1. `ExportOptions`: frozen dataclass `columns: tuple[str, ...]`, `sort_by: str | None = None`,
   `descending: bool = False`, `limit: int | None = None`. `__post_init__` raises `ValueError` for
   empty `columns`, a negative `limit`, or `descending=True` without `sort_by`.
2. `select_rows(rows, options) -> list[dict]`: sort by `sort_by` if set (respecting
   `descending`), then keep the first `limit` rows if set. Must not mutate `rows`.
3. `to_csv(rows, options, *, header: bool = True) -> str` and `to_markdown(rows, options) -> str`:
   byte-for-byte the output the legacy `export` produced for the same settings (Markdown always has
   its header row).

## How this connects
- **01-dataclasses**: the parameter object is a frozen dataclass with `__post_init__` validation.
- **16-kata-primitive-obsession**: same instinct: a bundle of primitives deserves a type.
- **27-kata-long-method**: splitting by behaviour (the flag) complements splitting by step.
- **28-kata-replace-conditional**: if formats keep multiplying (JSON, HTML), the next step is a
  `{"csv": to_csv, "md": to_markdown}` registry.
