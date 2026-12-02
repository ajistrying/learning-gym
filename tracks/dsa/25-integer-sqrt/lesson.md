# Search the answer: integer square root

**Why this pattern exists.** Binary search is not only for sorted arrays. It works on any **monotone
yes/no question** over an ordered range: false, false, ..., false, true, true, ..., true. Find the
boundary in O(log range) questions. Many optimization problems ("smallest capacity that works",
"largest size that fits") become: guess an answer, check it, halve the range. This is **binary search
on the answer**.

```
pred(x) = x*x > 30      x: 0 1 2 3 4 5 6 7 ...
                           F F F F F F T T ...
                                       ^ first true = 6, so floor(sqrt(30)) = 6 - 1 = 5
```

**A reusable helper.** `first_true(lo, hi, pred)`: the smallest `x` in `[lo, hi]` with `pred(x)` true,
assuming `pred` is monotone (once true, stays true). Template with the invariant "answer is in
`[lo, hi]`":

```
while lo < hi:
    mid = (lo + hi) // 2
    if pred(mid): hi = mid        # mid might be the answer
    else:         lo = mid + 1    # answer is to the right
return lo
```

If nothing in the range is true, return `hi + 1` (choose that convention explicitly; the template
above needs a small guard for it).

**Why not `n ** 0.5`?** Floats carry about 15-16 significant digits. For `n` around `10**30`,
`int(n ** 0.5)` can be off by one or more. Integer binary search is exact for any size.

**The rule for this exercise.** No `math` module (so no `math.isqrt` or `math.sqrt`), no `pow`, and no
fractional powers like `** 0.5` or `** (1 / 2)`; `x * x` or `x ** 2` is fine. The tests scan your code
(comments and strings are ignored).

## Your task (`exercise.py`)
1. `first_true(lo, hi, pred) -> int`: smallest `x` in `[lo, hi]` with `pred(x)` true, or `hi + 1` if
   none. Call `pred` O(log(hi - lo)) times (the tests count calls) and only with values inside
   `[lo, hi]`: never ask `pred(hi + 1)`.
2. `isqrt(n) -> int`: the largest integer `x` with `x * x <= n`, for `n >= 0`. Exact for huge `n`.
   Examples: `isqrt(0) == 0`, `isqrt(30) == 5`, `isqrt(36) == 6`, `isqrt(10**30) == 10**15`.
