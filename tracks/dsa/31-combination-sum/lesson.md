# Combinations that hit a target

**Why this pattern exists.** "Which bundles of items add up to exactly this budget?" is a search over
combinations where items may repeat. Backtracking again, with two new ideas: **a start index** to avoid
listing the same combination in different orders, and **pruning** to stop exploring branches that
cannot work.

```
candidates [2, 3, 6, 7], target 7
remaining 7: pick 2 -> 5: pick 2 -> 3: pick 2 -> 1: pick 2 -> -1  dead
                                       pick 3 -> 0  -> [2, 2, 3]
                          pick 3 -> 2: pick 3 -> -1 dead (start index stops it from picking 2 again)
             pick 7 -> 0  -> [7]
```

**Start index.** When you choose candidate `i`, the recursive call may choose candidates `i, i+1, ...`
(including `i` again, because reuse is allowed) but never anything before `i`. Every combination is
therefore generated in non-decreasing order exactly once: `[2, 2, 3]`, never `[3, 2, 2]`.

**Pruning.** Sort the candidates. In the loop, if `candidates[i] > remaining`, every later candidate is
bigger too: `break` instead of `continue`. On big targets this turns hopeless runtimes into instant
ones.

**Variant: each candidate at most once, input may contain duplicates.** Recurse with `i + 1` instead
of `i`, and skip `candidates[j] == candidates[j - 1]` when `j > start`, the same duplicate-skipping
rule as in subsets.

## Your task (`exercise.py`)
1. `combination_sum(candidates, target) -> list[list[int]]`: candidates are **distinct** positive ints;
   each may be used **any number of times**. Return every combination summing to `target`, each sorted
   ascending, the whole list sorted ascending.
2. `combination_sum_once(candidates, target) -> list[list[int]]`: candidates are positive and may
   repeat; each **position** may be used at most once. Return each distinct combination once, each
   sorted ascending, the list sorted.

Examples: `combination_sum([2, 3, 6, 7], 7) -> [[2, 2, 3], [7]]`;
`combination_sum_once([10, 1, 2, 7, 6, 1, 5], 8) -> [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]`.
A target of 0 has exactly one combination: `[[]]`.
The tests time a large target (under 1.5 seconds), so sort and prune with `break`.
