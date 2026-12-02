# Strategy pattern, the functional way

**Why this exists.** Code often has to do "the same thing, but differently": apply a discount,
pick a shipping rate, sort by some rule. The naive version is an `if kind == ...: elif ...:` chain
that grows with every new variant and has to be edited (and retested) each time.

**First principles**
- The *strategy pattern* says: pull each variant out behind a common interface, and let the caller
  hand in the variant it wants. The code that *uses* a strategy never changes when you add one.
- The classic Gang-of-Four version uses an interface plus one class per strategy. In Python a
  strategy with a single method is just a **function**. Type it with a `Callable` alias:
  `Discount = Callable[[int], int]`.
- Strategies that need configuration (10% vs 20%) are **closures** made by a small factory:
  `percentage(10)` returns a function that remembers `10`.
- A **dict of functions** (dispatch table) replaces `if/elif` when the strategy is chosen by name,
  e.g. from a coupon code or a CLI flag.

**Arjan's angle:** he regularly shows the class-based strategy pattern and then collapses it into
functions. Use classes only if a strategy genuinely carries state or several related methods.

## Your task (`exercise.py`)
Replace the `if/elif` in `checkout` with strategies. Amounts are integer cents.

1. `Discount = Callable[[int], int]`: takes the subtotal, returns the discount amount.
2. `no_discount(subtotal) -> 0`.
3. `percentage(pct: int) -> Discount`: discount of `subtotal * pct // 100`. `pct` outside 0..100
   raises `ValueError` when the factory is called.
4. `fixed(amount: int) -> Discount`: discount of `amount`, but never more than the subtotal.
5. `checkout(subtotal: int, discount: Discount = no_discount) -> int`: subtotal minus discount,
   never below 0.
6. `from_code(code: str) -> Discount`: parse coupon codes using a dict of factories keyed by prefix:
   `"PCT15"` -> `percentage(15)`, `"OFF500"` -> `fixed(500)`, `""` -> `no_discount`. Unknown
   prefixes or a non-numeric part raise `ValueError`.
