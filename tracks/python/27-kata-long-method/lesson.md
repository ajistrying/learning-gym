# Refactoring kata: characterization tests + extract function

**Why this exists.** Real jobs rarely start from a blank file. You inherit a 60-line function that
"works", nobody remembers every rule inside it, and customers depend on its exact output. Rewriting
from scratch is how bugs get in. The professional move is: **pin the behaviour first, then change the
shape in small, safe steps.**

**First principles**
- A **characterization test** describes what the code *does*, not what it *should* do. You make one
  by running the legacy code on realistic inputs and pasting its output into an assertion. Quirks
  (a 5% discount that floors to whole cents, a sticker line skipped because `qty` is 0) get pinned
  too: changing them is a *feature* decision, not part of a refactor.
- **Extract function**: take a block that does one thing, give it a name that says *what* (not
  *how*), and replace the block with a call. Comments like `# bulk discount` are often a function
  name waiting to happen.
- Look for **duplication** to extract first: the money formatting
  `str(x // 100) + "." + str(x % 100).zfill(2)` appears six times.
- Extracted business rules should be **pure**: inputs in, value out, no printing, no mutation. Then
  each rule is testable in one line (`tier_discount(5000, "silver") == 250`).
- Work in tiny steps and re-run the tests after each one. Red means undo the last step, not debug.
- Money is in **integer cents**. `//` floors exactly; floats would not.

**Arjan's angle:** "long function" is the first smell in his code-smell videos. The fix is almost
never clever: name the steps, give each its own function, and let the top-level function read like a
table of contents.

## Your task (`exercise.py`)
`generate_invoice(order) -> str` must return **exactly** the same text as today (the
characterization tests already pass: keep them green). Restructure it so that:

1. These pure functions exist (amounts are `int` cents):
   - `format_money(cents: int) -> str`: `5 -> "0.05"`, `123456 -> "1234.56"`.
   - `line_amount(price: int, qty: int) -> int`: `price * qty`, minus a floored 5% when `qty >= 10`.
   - `tier_discount(subtotal: int, tier: str) -> int`: gold 10%; silver 5% only when
     `subtotal >= 5000`; anything else 0 (floored).
   - `shipping_cost(net: int, country: str) -> int`: US 7.99 below 50.00 else free; DE/FR/NL 12.99
     below 100.00 else free; everywhere else 24.99.
   - `vat_rate(country: str) -> int`: DE 19, FR 20, NL 21, else 0.
2. **Every** function in the module is at most 15 non-blank lines (counting the `def` line). Small
   private helpers (`_row`, ...) are welcome.
3. `generate_invoice` does not modify the `order` it receives.

## How this connects
- **04-pure-functions**: the extracted rules are pure, which is what makes them trivially testable.
- **15-kata-god-class**: that kata split a class by responsibility; this one splits a *function* by
  step. Same reflex, smaller scale.
- **28-kata-replace-conditional** (next) attacks the `if country == ...` ladders you just isolated.
