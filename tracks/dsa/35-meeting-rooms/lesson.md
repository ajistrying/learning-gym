# How many meeting rooms?

**Why this pattern exists.** "How many things happen at once, at the worst moment?" Rooms needed for a
schedule, servers needed for a set of jobs, peak concurrent users from session logs. That is the
**maximum overlap** of a set of intervals.

**Half-open intervals.** Meetings are `[start, end)`: a meeting ending at 10 and one starting at 10
can use the same room. Get this detail right; it is a classic off-by-one.

**Approach 1: a min-heap of end times.** Sort meetings by start. Keep a heap holding the end time of
every room currently in use. For each meeting:
- if the earliest-ending room is free by now (`heap[0] <= start`), reuse it: pop that end time;
- push this meeting's end time.
The heap's largest size during the sweep is the answer.

```
sorted: [0,30) [5,10) [15,20)
[0,30):  heap [30]                 1 room
[5,10):  30 > 5, new room  [10 30] 2 rooms
[15,20): 10 <= 15, reuse   [20 30] still 2
```

**Approach 2: sweep line.** Turn each meeting into events `(start, +1)` and `(end, -1)`, sort them, and
keep a running count; the max is the answer. To honour half-open intervals, at equal times process the
`-1` before the `+1`. (Sorting tuples `(time, delta)` does that automatically, since -1 < +1.)

Both are O(n log n). The heap version also tells you *which* room frees up, which is handy for
assigning rooms.

## Your task (`exercise.py`)
Meetings are `(start, end)` tuples, half-open, with `start < end`.
1. `can_attend_all(meetings) -> bool`: True if no two meetings overlap (one person can attend all).
2. `min_rooms(meetings) -> int`: the minimum number of rooms so that no room hosts two overlapping
   meetings. No meetings means 0 rooms.

Examples: `min_rooms([(0, 30), (5, 10), (15, 20)]) == 2`, `min_rooms([(1, 5), (5, 10)]) == 1`,
`can_attend_all([(7, 10), (2, 4)]) is True`.
