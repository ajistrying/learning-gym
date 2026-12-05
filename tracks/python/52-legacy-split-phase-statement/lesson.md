# Legacy rescue: split phase, then add a second output format

**Why this exists.** "We need this report as HTML/Markdown/CSV too" is one of the most common
change requests. When the report code computes and formats in the same loop, the only way to
add a format is to copy the loop, and from then on every pricing rule lives in two places. The
fix is one of the most useful refactorings to know: **split phase**.

**First principles**
- A function that does two things in sequence (work out the numbers, then present them) can be
  split into two functions that talk through an **intermediate data structure**. Phase 1 knows
  the business rules. Phase 2 only knows layout.
- The intermediate data is a plain, immutable value: `StatementData` with its lines, discount and
  points. It's easy to assert on (no string parsing in tests), easy to log, and easy to send
  somewhere else (a JSON API, a PDF service).
- **The proof of the split:** you can build a `StatementData` by hand and render it with no member
  dict, no rates and no bookings. If a renderer needs any of those, pricing has leaked into
  presentation.
- Derived numbers (`subtotal`, `total`) can be properties on the data, so they can't drift out of
  sync with the lines.
- Order of work: extract phase 1 (`build_statement`), rewrite `statement` as
  `render_text(build_statement(...))`, keep the characterization tests green, and only then add
  `render_markdown`. The second renderer is the payoff, and it's almost free.
- Watch the stateful bit: pro members' 10 free desk hours are used up across bookings in order. A
  late-cancelled desk booking still uses free hours (legacy does it, so you keep it).

## Your task (`exercise.py`)
Keep `RATES`, `PRO_FREE_DESK_HOURS` and `statement(member, month, bookings) -> str` (exact same
text, input not modified). Add:

1. `StatementLine`: frozen dataclass `label: str, hours: int, amount: int` (cents, after free
   hours, rebates and the late-cancel half price; the label includes `" (late cancel)"`).
2. `StatementData`: frozen dataclass with fields in this order: `member: str` (the name),
   `month: str`, `lines: tuple[StatementLine, ...]`, `discount: int`, `points: int`, plus
   properties `subtotal` (sum of line amounts) and `total` (subtotal - discount).
3. `build_statement(member, month, bookings) -> StatementData`: all the rules. Unknown rooms
   raise `ValueError("unknown room: <room>")` here.
4. `render_text(data) -> str`: exactly the legacy text. It takes one argument and uses no
   `RATES`, `PRO_FREE_DESK_HOURS` or raw-input keys (`"plan"`, `"room"`, `"late_cancel"`).
5. `statement(...)` returns `render_text(build_statement(...))`.
6. **New requirement:** `render_markdown(data) -> str`, same restrictions:

```
# Statement for Ada (2026-11)

| Booking | Hours | Amount |
|:--|--:|--:|
| desk | 6 | 0.00 |
| pro discount | | -40.35 |

**Amount owed: 363.15**

You earned 29 points
```
One table row per line, then the `pro discount` row only when there is a discount. Blank lines
exactly as shown, and the text ends with a single `\n`.

## How this connects
- **27-kata-long-method** extracted steps inside one function. Split phase goes further and puts
  a data structure between the two halves.
- **29-functional-core-shell**: phase 1 is a pure core. Rendering and printing sit at the edge.
- **37-legacy-checkout-refactor** separated `price_cart` (data) from `format_receipt` (text),
  which is the same idea.
