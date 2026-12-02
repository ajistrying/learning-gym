# Days until a warmer day

**Why this pattern exists.** "For each element, find the next element to its right that is bigger"
(next greater element) shows up in stock spans, histogram areas, and skyline problems. Brute force
looks ahead from every position: O(n^2). A **monotonic stack** answers all positions in one pass.

**Idea.** Walk left to right. Keep a stack of indices whose answer is still unknown. Their
temperatures are **decreasing** (equal is allowed) from bottom to top (that is the "monotonic" part: anything warmer
would already have resolved them). When today's temperature arrives:
- while today is warmer than the day on top of the stack, today is that day's answer: pop it and
  record `today - that_day`;
- then push today; it now waits for its own warmer day.

```
temps:  73  74  75  71  69  72  76  73
i=1 74: pops 0 (73)          answer[0] = 1
i=2 75: pops 1               answer[1] = 1
i=3 71, i=4 69: push         stack: [2(75), 3(71), 4(69)]
i=5 72: pops 4, 3            answer[4] = 1, answer[3] = 2
i=6 76: pops 5, 2            answer[5] = 1, answer[2] = 4
left on stack: 6, 7          -> answer 0 (never warmer)
```

**Why O(n).** There is a `while` inside a `for`, but every index is pushed once and popped at most once.
Total work is at most 2n stack operations. This amortized argument is the same as in sliding windows.

Variations flip the comparison (next smaller), walk right to left (previous greater), or keep values
instead of indices; the skeleton stays.

## Your task (`exercise.py`)
`days_until_warmer(temps) -> list[int]`: for each day `i`, how many days you must wait for a
**strictly** warmer temperature; `0` if it never comes.

Example: `[73, 74, 75, 71, 69, 72, 76, 73] -> [1, 1, 4, 2, 1, 1, 0, 0]`. `[] -> []`.
Equal temperatures do not count as warmer: `[5, 5, 6] -> [2, 1, 0]`.
