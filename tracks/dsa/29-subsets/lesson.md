# All subsets (backtracking)

**Why this pattern exists.** Some problems really do ask for *every* candidate: all subsets, all
orderings, all ways to split a string. You can't beat the size of the output, but you can generate it
cleanly. **Backtracking** walks a decision tree depth-first: make a choice, recurse, then **undo** the
choice and try the next one. One shared partial answer, mutated and restored, instead of building
countless intermediate lists.

```
                     []
          take 1 /        \ skip 1
             [1]            []
        take 2/ \skip   take 2/ \skip
         [1,2]  [1]      [2]    []
         / \    / \      / \    / \
   [1,2,3][1,2][1,3][1] [2,3][2] [3] []      <- 2^3 leaves
```

**The template**

```
def backtrack(i, path):
    if i == len(nums):
        out.append(path[:])     # COPY: path keeps changing afterwards
        return
    path.append(nums[i]); backtrack(i + 1, path); path.pop()   # take
    backtrack(i + 1, path)                                     # skip
```

Forgetting the copy (`path[:]`) is the classic bug: every entry in `out` ends up being the same list,
which is empty at the end.

**Duplicates in the input.** For `[1, 2, 2]`, choosing "the first 2" or "the second 2" gives the same
subset twice. Sort first so equal values are adjacent; then, in a loop-style backtrack, at each depth
skip a value equal to the previous one *at that same depth* (`j > start and nums[j] == nums[j - 1]`).
You will see the same trick in permutations and combination sums.

**The rule for this exercise.** No `itertools` (the tests check).

## Your task (`exercise.py`)
1. `subsets(nums) -> list[list[int]]`: all subsets of a list of **distinct** values. Inside each subset
   keep the input order; the subsets themselves may come in any order.
2. `subsets_with_dups(nums) -> list[list[int]]`: the input may contain duplicates; return each distinct
   subset once, each sorted ascending, in any order.

Examples: `subsets([1, 2]) -> [[], [1], [2], [1, 2]]` (any order);
`subsets_with_dups([2, 1, 2]) -> [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]` (any order).
