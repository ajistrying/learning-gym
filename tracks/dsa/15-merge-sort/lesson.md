# Merge sort

**Why this exists.** Simple sorts (bubble, insertion, selection) compare items pairwise and cost
O(n^2): sorting a million items takes ~10^12 steps. Merge sort uses **divide and conquer** to get
O(n log n), about 2*10^7 steps for that million. Python's own `sorted` (Timsort) is a merge sort at
heart.

**The key fact:** merging two already-sorted lists is easy and linear. Look at the front of each,
take the smaller, repeat. Then:
1. A list of 0 or 1 items is sorted (base case).
2. Otherwise split it in half, sort each half recursively, merge them.

```
[5 2 4 1 3]
[5 2] [4 1 3]           split
[5][2] [4][1 3]
       ...
[2 5]  [1 3 4]          merge back up
[1 2 3 4 5]
```

**Why n log n.** There are log2(n) levels of halving, and at each level the merges together touch
all n items once.

**Stability.** A sort is *stable* if equal items keep their original relative order. That matters
when sorting records by one field after another. In `merge`, when the two fronts are equal, take from
the **left** list first, and merge sort is stable.

**The rule for this exercise.** No `sorted(`, `.sort(` or `heapq` in your code (the tests scan for
them; comments and docstrings are ignored). Compare items only with `<` or `<=`. The tests use items
that count comparisons and fail if a sort of `n` items uses more than `1.1 * n * log2(n)`, which rules
out O(n^2) sorts. A plain merge sort that compares once per item taken stays well under that.

## Your task (`exercise.py`)
- `merge(a, b) -> list`: merge two sorted lists into a new sorted list; on ties take from `a` first.
- `merge_sort(items) -> list`: return a new sorted list. Do not modify `items`. Must be stable.

Examples: `merge([1, 4], [2, 3, 5]) == [1, 2, 3, 4, 5]`, `merge_sort([5, 2, 4, 1, 3]) == [1, 2, 3, 4, 5]`.
