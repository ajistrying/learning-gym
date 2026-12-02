# Triplets that sum to zero

**Why this pattern exists.** Some problems reduce to a smaller one you already know. "Find three
numbers summing to zero" becomes: for each number `a`, find a *pair* summing to `-a`. And the pair
problem on sorted data is the two-pointer scan from the previous exercise. So: **sort once, fix one
element, two-pointer the rest.** O(n^3) becomes O(n^2).

```
sorted: [-4 -1 -1  0  1  2]
fix -1 (i=1):   lo -> [-1  0  1  2] <- hi    need pair summing to 1
                -1 + 2 = 1  -> triplet (-1, -1, 2), move both
                 0 + 1 = 1  -> triplet (-1, 0, 1)
```

**Duplicates are the real difficulty.** The answer must list each distinct triplet once. Sorting
makes duplicates adjacent, so you can skip them cheaply:
- skip an anchor `i` if `nums[i] == nums[i - 1]` (you already tried that value);
- after recording a triplet, move `lo` past all copies of its value (and `hi` past its copies).

**Early exit:** once the anchor is positive, every remaining number is positive too; nothing can sum
to zero.

Don't reach for a set of tuples to deduplicate at the end: it works, but hides the skipping logic,
which is the transferable skill (4-sum, k-sum, and "unique combinations" in backtracking use it too).

## Your task (`exercise.py`)
`three_sum_zero(nums) -> list[tuple[int, int, int]]`
- Return every **distinct** triplet of values (from three different positions) that sums to 0.
- Each triplet is in ascending order; the list is sorted ascending.
- Do not modify the input list.

Examples:
- `[-1, 0, 1, 2, -1, -4] -> [(-1, -1, 2), (-1, 0, 1)]`
- `[0, 0, 0, 0] -> [(0, 0, 0)]`
- `[1, 2, -2] -> []`

It must handle 1500 numbers in well under two seconds.
