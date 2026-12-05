# Rep: nested conditionals to guard clauses

The expense reviewer below is the classic **arrow anti-pattern**: the happy path is buried six levels
deep, and each rejection message sits in an `else` a screen away from the condition that caused it.
To add a rule you have to find the right nesting level and keep the brace pyramid balanced.

**Replace Nested Conditional with Guard Clauses**: handle each "can't continue" case first, return
immediately, and let the remaining code assume it holds.

```ts
if (!e.employeeActive) return "rejected: inactive employee"
if (e.submittedDaysAgo > 90) return "rejected: too old"
// ...the happy path, flat, at the bottom
```

Each guard is the negation of the old `if`. Order matters: keep the checks in the order the nested
version evaluated them, or rows like "inactive employee with a negative amount" change answer.
The test file is a characterization table that will catch it.

## Your task

Refactor `reviewExpense` in `exercise.ts` so that:

- every pinned row in the test table still passes;
- `exercise.ts` contains no `else` (comments and strings are ignored);
- braces nest **at most 2 deep** anywhere in the file (the function body plus one block; a guard
  without braces is depth 1);
- **new rule:** an `equipment` expense over 500 returns `"needs IT approval"`. It applies after the
  meals rule and before the manager threshold, so equipment over 1000 also needs IT approval.

## How this connects

- **TS 14 (flags to unions)** used the same characterization-table discipline.
- In the Python track, the **guard clauses** rep in the *Refactoring reps* module is this same drill;
  doing both shows the move is language-independent.
- Interviews: "can you make this more readable?" on a nested function is usually asking for exactly
  this, and the order-of-checks subtlety is what they watch for.
