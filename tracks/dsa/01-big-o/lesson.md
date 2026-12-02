# Big-O by counting operations

**Why this exists.** Stopwatch timings change with the laptop, the Python version and what else is
running. What does *not* change is how the amount of work **grows** when the input grows. Big-O is a
name for that growth: count the basic steps as a function of `n`, keep the fastest-growing term, drop
constants.

**First principles**
- Count how many times the innermost line runs. That count *is* the cost.
- Nested loops over the same `n` multiply: `n * n`.
- A loop that halves `n` each step runs about `log2(n)` times: 1024 -> 512 -> ... -> 1 is 10 steps.
- `n*(n-1)/2` is still O(n^2): constants and lower terms vanish as `n` grows.

**The doubling test.** Measure work at `n` and at `2n` and look at the ratio:

```
ratio f(2n)/f(n)    growth
~1                  O(1)        constant
a little over 1     O(log n)    log2(2n) = log2(n) + 1
~2                  O(n)        linear
~4                  O(n^2)      quadratic
```

The three loops for this exercise:

```python
# A: square                # B: triangle              # C: halving
for i in range(n):         for i in range(n):         while n > 1:
    for j in range(n):         for j in range(i+1, n):    n //= 2
        work()                     work()                 work()
```

## Your task (`exercise.py`)
1. `count_square(n)`, `count_triangle(n)`, `count_halving(n)`: return exactly how many times `work()`
   runs in loop A, B and C. They must be instant even for `n = 10**12`, so find the formula instead of
   running the loop. Examples: `count_square(3) == 9`, `count_triangle(4) == 6`, `count_halving(8) == 3`,
   `count_halving(1) == 0`, all return 0 for `n = 0`.
2. `classify(f)`: `f` takes `n` and returns an operation count. Compute `f(2000) / f(1000)` and return
   one of `"O(1)"`, `"O(log n)"`, `"O(n)"`, `"O(n^2)"`. Use these cut-offs on the ratio:
   below 1.05 is constant, below 1.5 is log, below 3 is linear, anything else is quadratic.
