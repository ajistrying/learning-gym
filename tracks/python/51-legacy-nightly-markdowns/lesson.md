# Legacy rescue: one giant nested `if` becomes rule objects

**Why this exists.** Every shop has one: a nightly job that grew a branch per product line, then
a special case for one product *name*, then a guard nobody remembers adding. Adding a category
means threading a new `elif` through four levels of nesting and hoping nothing else moves. This
is a common take-home and pairing exercise. The interviewer wants to see you pin the behaviour,
pull the rules apart, and make the new category a few lines of new code rather than an edit to
the existing branches.

**First principles**
- **Pin behaviour across many runs, not one.** A single night misses the branches that only
  fire later (past best-before, the cheese cap, clearance). The tests replay 1, 5 and 30 nights
  over a stock list that touches every category, and compare against recorded output.
- **Find the axis of change.** New requirements arrive *per category*, so the code should be split
  along that axis: one small object per category, all with the same `update(item)` method.
- **Replace conditional with polymorphism**, Python-style: a `Rule` Protocol, a dict
  `category -> rule`, and a lookup. The dispatcher (`update_inventory`) stops knowing any category
  names.
- **Special cases are data.** "The Sourdough starter never changes" is a lookup by name that
  returns the same do-nothing rule gift cards use. It doesn't need its own `if` inside the bakery
  rule.
- **Duplication becomes visible once things are separated.** Two categories that differ only in
  their percentages can share one parametrised class.
- **Read the quirks carefully** (inverted conditions, `if price < 5000` wrapping everything,
  `price > 0` guards). Rewriting them as early returns or `min`/`max` is fine *if* the tests stay
  green.

## Your task (`exercise.py`)
Keep `Item` unchanged. Keep `update_inventory(items) -> None` updating items in place with the
same results. Add:

1. `Rule(Protocol)` with `update(self, item: Item) -> None`.
2. `RULES: dict[str, Rule]` with entries for at least `"produce"`, `"cheese"`, `"bakery"`,
   `"seasonal"`, `"giftcard"` (and `"dairy"`, below).
3. `rule_for(item) -> Rule`: returns `RULES[item.category]` (the same object) for those
   categories, a do-nothing rule for the Sourdough starter, and a default rule for unknown
   categories (today's `else` branch: 5% off a night once past best-before).
4. `update_inventory` contains no `if`/`match`/conditional expression and no string literals,
   and is at most 6 non-blank lines.
5. Every function and method in the module is at most 12 non-blank lines.
6. **New requirement:** `"dairy"` loses value twice as fast as produce: 20% a night (floored), 40%
   once past best-before, never below 5 cents, and `days_left` goes down by one like everything else.

## How this connects
- **28-kata-replace-conditional** did this on a small switch. Here the conditions are nested and
  quirky, and one special case is keyed on a name instead of the category.
- **13-strategy**: each rule is a strategy, and `RULES` is the registry that picks one.
- **24-plugin-system**: a registry like `RULES` is how plugins add categories without editing the
  dispatcher.
