# Refactoring rep: duplicated code → extract a shared function

**The smell.** The same five lines (collapse whitespace, title-case, strip, lowercase, validate
the `@`) appear three times with different variable names. Copy-paste was the fastest way to ship
the second and third export.

**Why it hurts.** The copies *are* the rule, so a rule change is N edits, and the review can't tell
whether all N were made. Worse, copies drift: one export eventually lowercases and another doesn't,
and nobody knows which one is "right".

**The move: extract function, then replace each copy with a call**
1. Put two copies side by side and find what varies. Here only the *input field* varies
   (`customer["email"]` vs `partner["contact_email"]`), so the field's value becomes the parameter.
2. Extract the first copy into a well-named function that takes that value. Make it pure: a
   string in, a string out (or `ValueError`).
3. Replace each copy with a call, running the tests after each one.
4. Don't over-unify: the three rows still differ in their first and last columns. Three short,
   obvious row functions beat one `row(record, kind)` full of `if kind == ...`.
5. Now the new requirement is a single edit.

The rule of three: two similar blocks can be a coincidence; the third copy is a pattern. Here it's
also the *same business rule*, which matters more than textual similarity.

## Your task (`exercise.py`)
Keep `customer_row`, `lead_row` and `partner_row` producing exactly today's rows (and the same
`ValueError("invalid email: ...")` for a bad address), and:

1. `clean_name(raw: str) -> str`: collapse runs of whitespace to one space, then title-case.
2. `clean_email(raw: str) -> str`: strip and lowercase; raise `ValueError` whose message contains
   `"invalid email"` unless there is exactly one `@`.
3. Each row function calls both helpers and does no cleaning itself: no `.split`, `.title`,
   `.strip`, `.lower` or `.count` calls and no `raise` inside it (checked with `ast`).
4. **New rule:** `clean_email` drops a plus-tag from the local part:
   `"Ada+Newsletter@Example.com"` → `"ada@example.com"`. Every export picks it up.

## How this connects
- **27-kata-long-method**: there you extracted to *name* steps; here you extract to *dedupe* them.
- **42-rep-shotgun-surgery**: duplication is one cause of shotgun surgery; scattered data is another.
- **69-pytest-parametrize**: once the rule lives in `clean_email`, one parametrized test covers it
  for every export.
