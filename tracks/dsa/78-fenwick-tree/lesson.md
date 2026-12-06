# Fenwick tree (binary indexed tree)

**Why this exists.** You need "sum of `a[lo:hi]`" *and* "change `a[i]`", interleaved, many times.

| approach | update `a[i] += d` | range sum |
|---|---|---|
| plain array | O(1) | O(n) |
| prefix-sum array (21) | O(n), every later prefix changes | O(1) |
| **Fenwick tree** | **O(log n)** | **O(log n)** |

With n = q = 10^5, both naive columns cost ~10^10 operations. The Fenwick tree costs ~3·10^6.

**The idea: each cell owns a power-of-two block.** Use 1-based positions. Cell `i` stores the sum of the
`lowbit(i)` elements ending at `i`, where `lowbit(i) = i & -i` is the value of the lowest set bit
(`12 = 0b1100`, lowbit 4, so cell 12 owns positions 9..12).

```
position   1   2   3   4   5   6   7   8
lowbit     1   2   1   4   1   2   1   8
owns     [1] [1-2][3] [1-4][5] [5-6][7] [1-8]
```

**Prefix sum of the first `i` elements:** add `tree[i]`, then jump to the block just before it:
`i -= i & -i`. Each step clears the lowest set bit, so at most log2(n) steps.
`prefix(7) = tree[7] + tree[6] + tree[4]` = `[7] + [5-6] + [1-4]`.

**Point update at position `i`:** every block that *contains* `i` must change. They are found by
`i += i & -i` (add the lowest set bit), again O(log n) steps. `add(3)` touches cells 3, 4, 8.

A range sum is two prefix sums: `sum(a[lo:hi]) = prefix(hi) - prefix(lo)`.

**Counting inversions.** An inversion is a pair `i < j` with `a[i] > a[j]`. Scan left to right and keep
a Fenwick tree of *counts* of values seen so far. For `x`, the earlier values greater than `x` are
`seen_so_far - (number of earlier values <= x)`, which is one prefix query. Values can be up to 10^9, so
first **compress** them to ranks 0..k-1 (sort the distinct values; a dict maps value to rank). O(n log n).
Merge sort (15) also counts inversions in O(n log n); the Fenwick version generalizes to "count earlier
items in a value range" questions where merge sort does not fit.

**Index conventions in this exercise.** The public API is **0-based** like Python lists; convert to the
tree's 1-based positions inside (`i + 1`). `prefix_sum(i)` is the sum of the first `i` elements, i.e.
`a[0:i]`, so `prefix_sum(0) == 0`.

## Your task (`exercise.py`)
- `FenwickTree(n)`: n elements, all 0. Store the tree in `self._tree`, a list of length `n + 1`
  (index 0 unused). No other per-element storage is needed.
- `add(i, delta)`: `a[i] += delta` (delta may be negative). O(log n).
- `prefix_sum(i) -> int`: `sum(a[0:i])`. O(log n).
- `range_sum(lo, hi) -> int`: `sum(a[lo:hi])`, 0 when `lo == hi`. O(log n).
- `count_inversions(nums) -> int`: number of pairs `i < j` with `nums[i] > nums[j]` (equal values do
  not count), using your `FenwickTree`. Values are any ints; n up to ~10^5. No `bisect`.

Tests run 50,000 interleaved updates and queries on n = 100,000 and count inversions of 40,000 values,
each under a time limit.

## How this connects
It is prefix sums (**21**) made updatable, and the counting trick is the same "how many earlier items
satisfy X" question that a hash map answers for equality; a Fenwick tree answers it for *order*. The
segment tree (**79**) does the same job for any associative operation (min, max), at the cost of more
code. `i & -i` is the first entry in the bit tricks table of **81**.
