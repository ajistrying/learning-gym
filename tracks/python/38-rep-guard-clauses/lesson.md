# Refactoring rep: nested conditionals → guard clauses

**The smell.** "Arrow code": each rule adds one more level of indentation, so the happy path sits
six levels deep and every `else` is matched to an `if` a screen away. To answer "when do we deny a
refund?" you have to read the whole pyramid.

**Why it hurts.** Adding a rule means finding the right level to wedge it in, and it's easy to put
it inside the wrong branch. Reviewers can't see the rules as a list, because they aren't one.

**The move: replace nested conditional with guard clauses**
1. Find the special cases (every `denied: ...`). Each becomes a top-level
   `if <bad condition>: return "<reason>"` at the start of the function.
2. When you lift a check out of its `if`, **invert** the condition (`days <= 30` around the happy
   path becomes `if days > 30: return "denied: window closed"`).
3. Keep the **order** the old nesting implied: a refunded order with amount 0 says "already
   refunded" because status was checked first. The characterization tests pin this.
4. After a `return`, an `else` is dead weight: delete it and dedent.
5. What's left at the bottom is the happy path, unindented. Merge branches that return the same
   value (`items_returned or vip`).

## Your task (`exercise.py`)
Keep `refund_decision(order, today) -> str` returning exactly what it returns today, but:

1. No `if` statement may appear inside another `if`'s body, `elif` or `else` (an `elif` counts as a
   nested `if`). The test walks the function with `ast`.
2. No `if` in the function has an `else`/`elif` branch at all.
3. **New rule:** a *paid* order with `order.get("chargeback")` truthy returns `"denied: chargeback"`.
   Status checks ("already refunded", "not paid") still come first; the chargeback check comes
   before the refund-window check.

## How this connects
- **27-kata-long-method**: the same "make the function read like a list of rules" goal, via extraction.
- **28-kata-replace-conditional**: guard clauses fix *nesting*; polymorphism fixes the same switch
  repeated in many places. Different smells, different moves.
- **39-rep-named-constants**: the next rep pulls the remaining magic values out of rules like these.
