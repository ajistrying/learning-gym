# Merge k sorted lists

**Why this pattern exists.** Merging two sorted lists is the heart of merge sort. Real systems merge
**many**: a database combining sorted runs on disk, a log viewer interleaving files from 200 servers by
timestamp, a search engine merging posting lists. Comparing all k heads for every output item costs
O(k) each. A **min-heap of the current heads** gives the smallest head in O(log k).

```
lists:  [1 4 7]   [2 5 8]   [0 9]
heap of heads: (0, list 2) (1, list 0) (2, list 1)
pop 0 -> output 0, push next of list 2: (9, list 2)
pop 1 -> output 1, push (4, list 0)
...
```

**What to push.** Tuples `(value, list_index, position)`. The list index is a tie-breaker: when two
values are equal, Python moves on to compare the next tuple element; comparing an int is fine, while
comparing two arbitrary objects might not be. It also tells you where to fetch the next item.

**Why not just concatenate and sort?** It is O(n log n) instead of O(n log k), needs every list in memory
at once, and cannot work on streams (iterators that produce items lazily). The heap version only ever
holds k items.

The standard library ships this as `heapq.merge`; here you build it with `heappush`/`heappop`.

**The rule for this exercise.** Use `heapq.heappush`/`heappop` (or `heapify`). No `sorted`, `.sort` or
`heapq.merge` (the tests check).

## Your task (`exercise.py`)
`merge_k_sorted(lists) -> list`: `lists` is a list of sorted lists (some may be empty). Return one
sorted list with every item. When values are equal, items from an earlier list come first.

Examples: `[[1, 4, 7], [2, 5, 8], [0, 9]] -> [0, 1, 2, 4, 5, 7, 8, 9]`, `[] -> []`, `[[], []] -> []`.

The tests merge 1,000 lists of 200 items each.
