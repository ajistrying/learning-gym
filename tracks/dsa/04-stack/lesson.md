# Stack with O(1) minimum

**Why this exists.** Many problems have a "most recent unfinished thing" shape: the function you are
inside of (the call stack), the last opened bracket, the undo history. A **stack** is the structure for
that: you only touch the top. Push and pop at the top, last in, first out (LIFO).

```
push 5   push 3   push 7   pop -> 7
          |7|
   |3|    |3|      |3|
|5||5|    |5|      |5|
```

A Python list's `append`/`pop()` already work at the end in O(1) amortized (you built why in the
dynamic array exercise), so it is fine to use a list as the storage here. The interesting part is the
**invariant** you will add.

**The extra requirement: min in O(1).** Scanning for the minimum would be O(n). Instead keep a second
stack where entry `i` is "the minimum of everything at depth `<= i`". On push, store
`min(new, current_min)`; on pop, pop both. The two stacks always have the same height, so the top of
the second is always the answer.

```
values: 5 3 7      mins: 5 3 3
```

## Your task (`exercise.py`)
Implement `MinStack`:
- `push(x)`, `pop() -> x`, `peek() -> x` (top without removing), `min() -> smallest value currently in
  the stack`.
- `pop`, `peek` and `min` on an empty stack raise `IndexError`.
- `len(s)` and `is_empty()`.
- Every operation must be O(1): no `min(...)` over the stored values, no sorting.

Example: push 5, 3, 7 -> `min() == 3`; pop, pop -> `min() == 5`.
