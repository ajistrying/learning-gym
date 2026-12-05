# Order pipeline, part 2: a pricing rules engine

**Why this exists.** Marketing invents a new promotion every week. If promotions live in one
`if promo == ...` function (see `legacy_discount` in your stub), every launch edits and re-tests
the same function, and two promotions can't run at once. "Design a discount engine" is also one of
the most common take-home exercises, precisely because it shows whether you reach for this shape.

**First principles**
- **A rule is a strategy**: a function `Order -> Discount | None`. `None` means "doesn't apply".
  Returning a labelled `Discount` (not a bare number) lets a receipt explain itself.
- **Configure with closures.** `bulk_discount("pen", 10, 20)` validates its settings *once*, at
  configuration time, and returns the rule. Bad config fails at startup, not at checkout.
- **The engine is closed for modification, open for extension.** It loops over whatever rules it
  was given. A new promotion is a new function passed in; the engine and old rules don't change.
- **Compose rules from rules.** `best_of(a, b, c)` is itself a rule (the composite idea: a group
  looks like a single item), so "only the best of these three applies" needs no engine changes.
- **Every rule sees the original order**, and discounts are summed. That keeps rules independent
  (order of rules doesn't change the result) and the total is capped so it never goes below zero.
- Money rounding is already handled by `Money` from part 1, so rules can just multiply.

**Arjan's angle:** reach for functions and closures first; a class per rule is only worth it when
a rule needs several methods or state. The engine should know the *shape* of a rule, never a
particular rule.

## Your task (`exercise.py`)
`domain.py` (part 1's reference: `Money`, `LineItem`, `Order`, ...) is in your folder. Amounts in
discounts are positive (money off).

1. `Discount`: frozen dataclass `label: str`, `amount: Money`.
2. `PricingRule = Callable[[Order], Discount | None]`.
3. Rule factories (each returns a `PricingRule`; percentages are `int | Decimal` and must be in
   `(0, 100]`, else `ValueError` when the factory is called):
   - `percent_off(pct, label=None)`: pct of the subtotal, label defaults to `f"{pct}% off"`;
     `None` for an empty order.
   - `bulk_discount(sku, min_qty, pct)`: pct off that sku's line total when its quantity is at
     least `min_qty`. Label `f"bulk {SKU}"` (sku normalised like `LineItem` does).
   - `buy_n_get_one_free(sku, n)`: one unit free for every `n + 1` bought. Label
     `f"buy {n} get 1 free {SKU}"`. `n < 1` -> `ValueError`. `None` when nothing is free.
   - `coupon(code, amount, min_subtotal)`: fixed `amount` off, labelled `code`, when the order
     has lines and its subtotal is at least `min_subtotal`.
   - `best_of(*rules)`: the single largest discount among the rules that apply (first wins a
     tie), or `None`.
4. `Quote`: frozen dataclass `subtotal: Money`, `discounts: tuple[Discount, ...] = ()`, with
   properties `total_discount` (sum, capped at the subtotal) and `total` (subtotal minus that).
5. `PricingEngine(rules: Iterable[PricingRule] = ())`: keeps its own copy of the rules.
   `quote(order) -> Quote` runs every rule on the order, keeps the non-`None`, non-zero discounts
   in rule order.

## How this connects
- **13-strategy**: rules are strategies, configured with closures; same open/closed argument.
- **09-composition**: the engine *has* rules instead of subclasses per promotion; `best_of`
  composes rules into a rule.
- **04-pure-functions**: rules don't mutate the order, so they are trivially testable.
- **34-order-domain**: `Money` does all the rounding, `Order.line_for` finds lines.
