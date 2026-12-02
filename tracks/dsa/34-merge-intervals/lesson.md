# Merge and insert intervals

**Why this pattern exists.** Calendars, booked rooms, IP ranges, genome regions, time windows in logs:
data that is a range `[start, end]`. Comparing every pair of ranges for overlap is O(n^2). **Sort by
start**, and overlaps can only happen between neighbors in that order, so one sweep handles them.

```
input:   [1,3] [8,10] [2,6] [15,18]
sorted:  [1,3] [2,6] [8,10] [15,18]
sweep:   [1,3] + [2,6] -> 2 <= 3 overlap -> [1,6]
         [8,10]: 8 > 6, start new
         [15,18]: new
result:  [1,6] [8,10] [15,18]
```

**The overlap test after sorting.** Keep the last merged interval `[ms, me]`. A new `[s, e]` has
`s >= ms` (sorted!), so it overlaps exactly when `s <= me`. Then extend: `me = max(me, e)`. The `max`
matters: `[1, 10]` followed by `[2, 3]` must stay `[1, 10]`.

**Closed intervals here.** `[1, 4]` and `[4, 5]` share the point 4, so they merge into `[1, 5]`.
(Meeting times are usually half-open, `[start, end)`, where touching does *not* conflict. You will see
that in the next exercise. Always ask which one you have.)

**Inserting into a sorted, non-overlapping list** needs no sort: copy intervals that end before the new
one starts, absorb every interval that overlaps it (extend the new one), then copy the rest. One pass.

```
[[1,2],[3,5],[6,7],[8,10],[12,16]] insert [4,8]
keep [1,2]; absorb [3,5],[6,7],[8,10] -> [3,10]; keep [12,16]
```

## Your task (`exercise.py`)
Intervals are `(start, end)` tuples with `start <= end`, closed at both ends.
1. `merge_intervals(intervals) -> list[tuple[int, int]]`: merge all overlapping or touching intervals;
   return them sorted by start. Do not modify the input.
2. `insert_interval(intervals, new) -> list[tuple[int, int]]`: `intervals` is already sorted and
   non-overlapping; insert `new`, merging as needed, in O(n).
