# Smell kata: break up a god class

**Why this exists.** "Manager" classes start small and absorb everything nearby: parsing input,
crunching numbers, formatting output, writing files. Soon every change touches the same class,
every test needs the whole thing set up, and nobody dares refactor it. This is the **god class**.

**First principles**
- **Single responsibility**: a unit should have one *reason to change*. Count the reasons in
  `SalesManager`: the CSV format, the statistics, the report layout, and the storage medium. Four.
- Look for clusters: which methods use which data? Those clusters are your new units.
- Data that flows between steps deserves a type: a frozen `Sale` dataclass instead of dicts
  with string keys.
- Refactor in small steps with the behaviour pinned by tests. The output must stay byte-for-byte
  identical; only the structure changes.
- Not every responsibility needs a class. Stateless computations are happier as functions.

**Arjan's angle:** his code-smell videos keep returning to this one. Split along responsibilities,
pass data explicitly between the pieces, and keep I/O (here: saving) at the very edge. The result is
usually *less* code, and each part is testable alone.

## Your task (`exercise.py`)
`SalesManager` works. Replace it with these pieces (and delete `SalesManager`):

1. `Sale`: frozen dataclass with `region: str`, `product: str`, `amount: float`.
2. `parse_sales(csv_text: str) -> list[Sale]`: the first line is a header; skip it.
3. `total(sales) -> float`, `by_region(sales) -> dict[str, float]` (keys sorted alphabetically),
   `top_product(sales) -> str` (highest summed amount; ties go to the alphabetically first name).
4. `render_report(sales: list[Sale]) -> str`: exactly the same text `SalesManager.render()`
   produced.
5. `save_report(text: str, path: str | Path) -> None`: the only function that does I/O.

None of the functions in 2-4 may touch the file system.
