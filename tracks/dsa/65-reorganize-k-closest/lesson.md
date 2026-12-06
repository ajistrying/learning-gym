# Greedy with a heap: reorganize string and k closest points

Two problems that share one move: **keep candidates in a heap and let it hand you the right one
next.** In the first, the heap makes a greedy choice at every step; in the second, it keeps only the
k best seen so far.

## Reorganize string (no two adjacent equal)

Rearrange `"aaabbc"` so no two equal characters touch: `"ababac"`.

**When is it impossible?** If a character appears more than `(n + 1) // 2` times. Even in the best
layout (slots 0, 2, 4, ...) it only fits `ceil(n / 2)` times. That bound is also sufficient, and the
greedy below proves it constructively.

**The greedy choice.** The most frequent character is the bottleneck: if you postpone it, it piles up
at the end with nothing to separate its copies. So at every step **place the most frequent character
that is allowed**, i.e. not the one you just placed. A max-heap of `(-count, char)` gives "most
frequent" in O(log a). To enforce "not the one you just placed", **hold it out for one turn**:

```
pop the top (most frequent allowed char), append it
push back the char held out last turn (it is allowed again)
hold the char you just used (if it has copies left)
```

```
s = aaabbc     heap: a3 b2 c1
pop a -> "a"       held a2
pop b -> "ab"      push a2, held b1        heap: a2 c1
pop a -> "aba"     push b1, held a1        heap: b1 c1
pop b -> "abab"    push a1, held none (b used up)    heap: a1 c1
pop a -> "ababa"   held none               heap: c1
pop c -> "ababac"  done
```

If the heap empties while a character is still held, it had to go next to itself: return `""`.
(Ties break by character because the tuples compare `(-count, char)`.)

**The same pattern, "task scheduler":** tasks with a cooldown `n` between equal tasks; minimize total
time. Same max-heap, but each used task waits in a queue for `n` turns instead of one, and idle slots
appear when the heap is empty. (There is also a closed form: `max(len(tasks), (maxcount - 1) * (n + 1)
+ number_of_tasks_with_maxcount)`, which 58 derives.)

## k closest points to the origin

Return the `k` points nearest `(0, 0)`. Sorting all of them is O(n log n). As in top-k (32), keep a
**heap of size k** holding the best k so far, with the **worst of them on top** so it's the one evicted.
"Closest" means small distance, so the worst is the *largest* distance: a **max-heap**, which in
`heapq` means negated keys.

- Compare **squared** distances `x*x + y*y`: same order, no floats, no `sqrt`.
- Put tie-breakers in the key tuple: `(-(dist), -x, -y)` makes the heap top the point that is worst
  by `(dist, x, y)`.

```
k = 2, points (3,3) d18, (5,-1) d26, (-2,4) d20
push (3,3), (5,-1)     top (worst) is (5,-1) d26
(-2,4) d20 beats 26 -> heapreplace: keep (3,3) d18, (-2,4) d20
answer sorted: [(3,3), (-2,4)]
```

## Your task (`exercise.py`)
1. `reorganize(s: str) -> str`: any rearrangement of `s` with no two equal adjacent characters, or
   `""` if impossible. `"" -> ""`. The tests check the property, not one specific string.
2. `k_closest(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]`: the `k` points
   closest to the origin by Euclidean distance, ordered by `(squared distance, x, y)`; if `k` exceeds
   the number of points, all of them in that order. Use a heap of size k.

Examples: `reorganize("aab") -> "aba"`, `reorganize("aaab") -> ""`,
`k_closest([(1, 3), (-2, 2)], 1) -> [(-2, 2)]`,
`k_closest([(3, 3), (5, -1), (-2, 4)], 2) -> [(3, 3), (-2, 4)]`.

The tests use a 100,000-character string and 200,000 points.

## Interview variants
- Task scheduler (cooldown n): above.
- Rearrange string k distance apart: hold characters out for k turns in a FIFO queue.
- Longest happy string (at most two equal in a row): same heap, the rule decides when the top must
  sit out and the second best is used instead.
- K closest to a point other than the origin, or k closest *values* to x in a sorted array (binary
  search + two pointers beats a heap there).
- K closest with quickselect: O(n) average, a good follow-up answer when the data fits in memory.

## How this connects
Top-k with a size-k heap is 32; merging k lists (33) and meeting rooms (35) also keep the "next
relevant" item on a heap top. The greedy-plus-proof shape (pick the bottleneck first, argue why it is
safe) continues in the Greedy module (56-58, where 58 revisits the task scheduler) and returns in interval scheduling and Huffman coding.
