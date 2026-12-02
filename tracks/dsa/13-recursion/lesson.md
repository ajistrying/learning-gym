# Recursion basics

**Why this exists.** Many problems are defined in terms of smaller copies of themselves: a folder
contains folders, a tree contains subtrees, a sorted list is a sorted smaller list plus one item.
Recursion lets the code follow that shape. Merge sort, quicksort, tree and graph traversals and
backtracking are all recursion.

**The recipe**
1. **Base case:** the smallest input you can answer directly (empty list, n == 0). Without it you
   recurse forever.
2. **Recursive case:** shrink the problem, trust the recursive call to solve the smaller one (the
   "leap of faith"), and combine.

```
total([3, 1, 4])
= 3 + total([1, 4])
      = 1 + total([4])
            = 4 + total([])
                  = 0          <- base case; then the stack unwinds: 4, 5, 8
```

**The call stack is real memory.** Each pending call is a frame. Python stops at about 1000 frames
(`RecursionError`). So "shrink by one" recursion only works for small inputs; "shrink by half"
recursion has depth log2(n) and is safe for anything.

**Fast power** shows the difference: `x**n = (x**(n//2))**2`, times one extra `x` if `n` is odd.
Compute the half once and square it; calling it twice would throw away the gain.

**The rule for this exercise.** No `for`/`while` loops (comprehensions and generator expressions
count, they contain `for`) and no built-ins that do the job (`sum`, `reversed`, `**`, `pow`, `[::-1]`).
Every function must recurse. The tests scan your code for those words and symbols; comments and
docstrings are ignored, so feel free to mention them there.

## Your task (`exercise.py`)
- `total(nums) -> int`: sum of a list (lists will have at most 500 items).
- `reverse(s) -> str`: reverse a string (at most 500 chars).
- `power(x, n) -> number`: `x` to the integer `n >= 0`, in O(log n) calls. Must work for `n = 10_000`.
- `flatten(nested) -> list`: flatten arbitrarily nested lists: `[1, [2, [3, []], 4]] -> [1, 2, 3, 4]`.
