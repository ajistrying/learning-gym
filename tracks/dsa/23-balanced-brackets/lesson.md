# Balanced brackets and postfix evaluation

**Why this pattern exists.** Whenever the thing you must handle next is "the most recent thing that is
still open", reach for a **stack**. Brackets are the classic: a closing bracket must match the latest
unmatched opener, not just any opener. Counting `(` versus `)` is not enough: `"([)]"` has matching
counts but is wrong.

```
input:  {  [  (  )  ]  }
stack:  {  {[ {[( {[  {   (empty)   -> balanced
```

**Rules for brackets.** Push openers. On a closer: if the stack is empty, or the top is not the
matching opener, it is unbalanced; otherwise pop. At the end, the stack must be empty (leftover
openers were never closed).

**Postfix (reverse Polish) notation** is the same idea applied to arithmetic. Operators come after
their operands, so no parentheses are needed: `3 4 + 2 *` means `(3 + 4) * 2`. Evaluate by pushing
numbers; an operator pops two numbers (the **second** pop is the left operand!), applies itself and
pushes the result. Calculators, the JVM and Python's own bytecode run on exactly this kind of stack.

```
tokens: 3   4   +   2   *
stack:  3   3 4  7  7 2  14
```

## Your task (`exercise.py`)
1. `is_balanced(s) -> bool`: `s` may contain `()[]{}` and any other characters, which are ignored.
   Examples: `"{[()]}" -> True`, `"([)]" -> False`, `"(" -> False`, `"a(b)c" -> True`, `"" -> True`.
2. `eval_rpn(tokens) -> int`: tokens are integer strings (possibly negative, like `"-3"`) and the
   operators `+ - * /`. Division truncates **toward zero** (`7 / -2 == -3`), unlike Python's `//`.
   The input is always a valid expression.
   Example: `["3", "4", "+", "2", "*"] -> 14`, `["10", "3", "-"] -> 7`.
