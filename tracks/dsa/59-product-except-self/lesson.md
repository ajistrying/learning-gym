# Product except self and longest consecutive run

Two interview staples that look like they need sorting or division and need neither.

## Product of everything except yourself

**The obvious idea and why it fails.** Multiply everything, then divide by `nums[i]`. Interviewers
ban division, and it breaks anyway: one zero makes the total 0 and you cannot divide by it. The
brute force (multiply the other n-1 numbers for every i) is O(n^2).

**First principles.** Whatever is "everything except i" splits into two pieces that do not overlap:

```
answer[i] = (nums[0] * ... * nums[i-1])  *  (nums[i+1] * ... * nums[n-1])
          =        prefix product        *         suffix product
```

Both pieces are running products, exactly like prefix sums with `*` instead of `+`. Compute the
prefix pass straight into the output, then sweep right to left with one running suffix variable.

```
nums        2    3    4    5
prefix      1    2    6   24      out[i] = product of nums[0..i-1]
suffix     60   20    5    1      product of nums[i+1..n-1]
answer     60   40   30   24      prefix * suffix
```

Trace of the second pass: `suf = 1`; i=3: out=24*1, suf=5; i=2: out=6*5=30, suf=20; i=1: out=2*20=40,
suf=60; i=0: out=1*60=60.

Zeros need no special case: they simply flow into the running products. O(n) time, O(1) extra space
if you don't count the output.

## Longest run of consecutive values

`[100, 4, 200, 1, 3, 2]` contains `1, 2, 3, 4`: length 4. Sorting gives O(n log n). The O(n) version
uses a **hash set** and one observation: **a run should only be counted from its smallest member.**
`x` starts a run exactly when `x - 1` is not in the set.

```
set = {100, 4, 200, 1, 3, 2}
100: 99 absent -> start. 101 absent. length 1
4:   3 present -> not a start, skip
200: start, length 1
1:   0 absent -> start. 2, 3, 4 present, 5 absent. length 4   <- best
3, 2: not starts, skip
```

**Why it is O(n).** There is a `while` inside the `for`, but the `while` only runs from starts, and
each number belongs to exactly one run. Every number is stepped over once by an inner loop in total.
Same amortized argument as sliding windows and monotonic stacks. (Iterate over the set, not the
list, so duplicates don't re-walk the same run.)

## Your task (`exercise.py`)
1. `product_except_self(nums: list[int]) -> list[int]`: `out[i]` is the product of every element
   except `nums[i]`. **No division** (`/` and `//` are banned by the tests). `[] -> []`, `[7] -> [1]`
   (the empty product is 1).
2. `longest_consecutive(nums: list[int]) -> int`: length of the longest run of consecutive integers
   that all appear in `nums` (any order, duplicates allowed). `[] -> 0`. No sorting (`sorted` and
   `.sort` are banned).

Examples: `product_except_self([2, 3, 4, 5]) -> [60, 40, 30, 24]`,
`product_except_self([2, 0, 3, 4]) -> [0, 24, 0, 0]`, `longest_consecutive([100, 4, 200, 1, 3, 2]) -> 4`,
`longest_consecutive([0, 0, -1]) -> 2`.

The tests use 100,000 numbers, so O(n^2) times out.

## Interview variants
- "Do it in O(1) extra space": reuse the output array for the prefix pass (what you just did).
- Count zeros first, then division would work: 0 zeros, 1 zero, 2+ zeros are three cases. Good to
  mention, but the prefix/suffix version is what they want.
- Longest consecutive with union-find (union x with x+1): also near O(n), handy if numbers stream in.
- "Trapping rain water" (next exercise) uses the same prefix-from-the-left / suffix-from-the-right
  shape with `max` instead of `*`.

## How this connects
Prefix products are prefix sums (21) under another operation; the "left pass + right pass" shape
returns in trapping rain water (60) and candy-style greedy problems. The "only start from the
smallest member" check is the hash-set analogue of the amortized argument behind sliding windows
(19) and monotonic stacks (24).
