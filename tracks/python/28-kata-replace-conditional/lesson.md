# Refactoring kata: replace conditional with polymorphism

**Why this exists.** A *type code* (`plan == "pro"`) checked in many places is a design waiting to
fail. Every new plan means hunting down every `if/elif` ladder, and the one you miss becomes a bug
(usually the `else: raise` firing in production). The rules for one plan are smeared across the
file instead of living together.

**First principles**
- Count the switches that test the *same* code. One switch is fine. Three in parallel means the
  code wants to be a **type**: each branch becomes a class, each switch becomes a method.
- Now the rules for "pro" sit in one place (`ProPlan`), and adding "team" is **additive**: write a
  class, register it. Existing code is not edited (the open/closed principle).
- You still need *one* place that turns the string from the outside world into an object: a
  **registry** (a dict). That lookup is the only "switch" left, and it's data, not logic.
- Python gives you three shapes for this, pick the lightest that fits:
  - a `dict[str, Callable]` when each case is a single function;
  - classes behind a `Protocol` when each case has several related behaviours (this kata);
  - `match` on an `Enum` when the set of cases is closed and small, and you want the type checker
    to flag missing cases.
- Don't overdo it: a single two-branch `if` does not need a class hierarchy.

**Arjan's angle:** this is the strategy pattern arrived at by refactoring instead of up front. He
often shows the dict-of-functions version first, then reaches for classes + Protocol when each
strategy needs more than one method.

## Your task (`exercise.py`)
Keep `monthly_bill(plan, seats)`, `can_use(plan, feature)` and `support_sla_hours(plan)` behaving
exactly as now (tests pin them), but:

1. `Plan(Protocol)` with `price(self, seats: int) -> int`, `allows(self, feature: str) -> bool`,
   `sla_hours(self) -> int | None`.
2. `FreePlan`, `ProPlan`, `EnterprisePlan` implement it (the free plan's 3-seat `ValueError` moves
   into `FreePlan.price`).
3. `PLANS: dict[str, Plan]`, `register_plan(code: str, plan: Plan) -> None`, and
   `get_plan(code: str) -> Plan` that raises `ValueError` for an unknown code.
4. The three public functions contain **no** `if`, `match` or conditional expression: they look
   the plan up and delegate. The tests check this with `ast`, and they register a brand-new
   `StudentPlan` to prove you can extend without editing.

## How this connects
- **13-strategy**: same pattern; there you designed it, here you discover it inside legacy code.
- **10-protocols**: plans satisfy `Plan` structurally, so a test's `StudentPlan` needs no import.
- **03-enums-match**: the alternative when the set of cases is closed.
- **27-kata-long-method**: extracting `shipping_cost(net, country)` there is the step *before*
  this one; its country switch is the next candidate.
- **24-plugin-system**: a registry that third parties add to is the same idea at a larger scale.
