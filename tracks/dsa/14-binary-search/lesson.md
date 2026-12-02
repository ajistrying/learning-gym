# Binary search and its variants

**Why this exists.** Looking for a value in an unsorted list means checking everything: O(n). If the
list is **sorted**, one comparison with the middle tells you which half cannot contain the answer.
Throw it away, repeat. That is O(log n): 20 probes for a million items, 30 for a billion.

```
find 23 in [2 5 8 12 16 23 38 56 72 91]
lo=0 hi=9  mid=4 (16) < 23 -> lo=5
lo=5 hi=9  mid=7 (56) > 23 -> hi=6
lo=5 hi=6  mid=5 (23) found
```

**Getting it right: the invariant.** Off-by-one bugs disappear if you state what `lo` and `hi` mean
and keep it true. A versatile template is **lower bound** on a half-open range `[lo, hi)`:
"everything left of `lo` is `< target`, everything from `hi` on is `>= target`". Loop while
`lo < hi`; if `a[mid] < target` set `lo = mid + 1`, else `hi = mid`. When they meet, `lo` is the
first index whose value is `>= target` (or `len(a)` if none).

Most variants are a lower bound in disguise: the last occurrence of `t` is `lower_bound(t + 1) - 1`
for integers, or a mirror-image search.

**Rotated sorted array** (`[15, 18, 2, 3, 6, 12]`): at any `mid`, at least one half is sorted.
Check whether the target lies inside that sorted half's range; go there, otherwise go to the other half.

**The rule for this exercise.** No `bisect` (the tests scan your code for the word; comments are
fine), no `in`/`.index`/`for` scans. The tests pass a special sequence that counts element reads and
fails a call that reads more than `3 * ceil(log2(n + 1)) + 6` elements. **Every `nums[i]` counts, even
re-reading the same index**, so read each probed element once into a local variable. In the rotated
search that means at most three reads per step (`nums[mid]`, `nums[lo]`, `nums[hi]`).

## Your task (`exercise.py`)
`nums` supports only `len(nums)` and `nums[i]`.
- `binary_search(nums, target) -> int`: an index of `target`, or `-1`.
- `lower_bound(nums, target) -> int`: first index `i` with `nums[i] >= target`, `len(nums)` if none.
- `first_last(nums, target) -> tuple[int, int]`: first and last index of `target`, or `(-1, -1)`.
- `search_rotated(nums, target) -> int`: `nums` is a sorted list of **distinct** values rotated by
  some amount; return the index of `target` or `-1`.
