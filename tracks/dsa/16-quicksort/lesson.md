# Quicksort

**Why this exists.** Merge sort needs O(n) extra memory for merging. Quicksort sorts **in place** and
is usually faster in practice, which is why C's `qsort` and many standard libraries build on it.
It is divide and conquer done the other way round: do the work *before* recursing.

1. Pick a **pivot**.
2. **Partition**: rearrange so everything smaller than the pivot is on its left and everything else
   is on its right. The pivot is now in its final sorted position.
3. Recurse on the two sides. No merge step needed.

**Lomuto partition** of `a[lo..hi]` with pivot `a[hi]`: keep a boundary `i` (start at `lo`). Scan
`j` from `lo` to `hi - 1`; whenever `a[j] < pivot`, swap it to position `i` and advance `i`. Finally
swap the pivot into `a[i]` and return `i`.

```
pivot 4:  [7 2 9 1 4]  ->  [2 1 | 4 | 7 9]    returns 2
```

**The pivot decides everything.** A good pivot splits roughly in half: O(n log n). A terrible one
(always the max or min) splits n into n-1 and 0: O(n^2) time and recursion n deep. Always taking the
last element is terrible on already-sorted input, which is common in real life. Fix: pick a **random**
index and swap it to `hi` before partitioning. Then no particular input is bad.

(Many equal keys are another weak spot of Lomuto: three-way partitioning fixes it. Not required here.)

**The rule for this exercise.** No `sorted`, `.sort` or `heapq` in your code (comments are fine); use the
`random` module for the pivot.
The tests seed `random`, count comparisons, and include sorted and reverse-sorted inputs.

## Your task (`exercise.py`)
- `partition(a, lo, hi) -> int`: Lomuto partition of `a[lo..hi]` (inclusive) using `a[hi]` as the
  pivot, exactly as described; returns the pivot's final index.
- `quicksort(a) -> None`: sort the list in place with random pivots (swap a random element of the
  range into `hi`, then call `partition`).
