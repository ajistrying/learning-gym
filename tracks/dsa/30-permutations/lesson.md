# All orderings (permutations)

**Why this pattern exists.** Ordering problems (schedules, routes through every city, arrangements)
need every permutation. Same backtracking idea as subsets, but the decision at each depth is
different: not "take or skip item i", but "**which unused item goes in this position?**"

```
position 0:      1            2            3
position 1:    2   3        1   3        1   2
position 2:    3   2        3   1        2   1
              123 132      213 231      312 321
```

**The template**

```
def backtrack(path):
    if len(path) == n:
        out.append(path[:]); return
    for i in range(n):
        if used[i]: continue
        used[i] = True; path.append(items[i])
        backtrack(path)
        path.pop(); used[i] = False        # undo, in reverse order
```

A `used` list of booleans is O(1) per check; `if x in path` would be O(n) and also breaks with
duplicate values.

**Duplicates.** With `"aab"` the two a's produce identical orderings. Sort the items, then at each
position skip item `i` when it equals item `i - 1` and item `i - 1` is **not** currently used. Read
that as: "among equal values, always place them in their original left-to-right order". That
guarantees each distinct ordering is built exactly once, with no set needed afterwards.

**The rule for this exercise.** No `itertools` (the tests check). Generating all orderings and
deduplicating with a set also defeats the point: for 8 equal items it would build 40,320 orderings to
keep one. The tests check speed on such an input.

## Your task (`exercise.py`)
1. `permutations(items) -> list[list]`: all orderings of a list of **distinct** items, in lexicographic
   order of positions (the order the template above produces: `[1,2,3]`, `[1,3,2]`, `[2,1,3]`, ...).
2. `unique_permutations(items) -> list[list]`: items may repeat; return every distinct ordering exactly
   once, sorted ascending.

Examples: `permutations([1, 2, 3])` has 6 lists starting with `[1, 2, 3]`;
`unique_permutations(["a", "a", "b"]) -> [["a","a","b"], ["a","b","a"], ["b","a","a"]]`.
