# Pair with a target sum (sorted input)

**Why this pattern exists.** The brute-force way to find two numbers adding up to a target checks
every pair: O(n^2). When the input is **sorted**, each comparison tells you something about a whole
group of pairs, and you can discard one element per step. That is the **two pointers** pattern: two
indices that walk toward each other (or in the same direction), each move justified by the ordering.

```
target 13
[1  3  4  6  9  11]
 lo             hi     1+11 = 12 < 13  -> 1 is too small even with the max: lo++
    lo          hi     3+11 = 14 > 13  -> 11 is too big even with the min: hi--
    lo       hi        3+9  = 12 < 13  -> lo++
       lo    hi        4+9  = 13       -> found (2, 4)
```

**Why it is safe.** If `a[lo] + a[hi] < target`, then `a[lo]` plus *any* remaining value is also too
small (they are all `<= a[hi]`), so `lo` can be thrown away. Symmetric argument for `hi`. Every step
removes one candidate and no valid pair is ever skipped.

Two pointers shows up whenever order lets you reason about many pairs at once: merging, removing
duplicates in place, palindromes, partitioning, and (next exercise) 3-sum.

**The rule for this exercise.** The tests pass a sequence that counts element reads; the budget is
linear (about 3 reads per element), so a nested loop fails.

## Your task (`exercise.py`)
`pair_with_sum(nums, target) -> tuple[int, int] | None`
- `nums` is sorted ascending (may contain duplicates and negatives) and supports `len` and integer indexing
  only (no slicing).
- Return indices `(i, j)` with `i < j` and `nums[i] + nums[j] == target`, or `None` if no pair exists.
  If several pairs work, any one is accepted.

Examples: `pair_with_sum([1, 3, 4, 6, 9, 11], 13) -> (2, 4)`,
`pair_with_sum([2, 2], 4) -> (0, 1)`, `pair_with_sum([5], 10) -> None`.
