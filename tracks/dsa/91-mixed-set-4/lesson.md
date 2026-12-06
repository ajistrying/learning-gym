# Mixed set 4

Three unrelated problems, as in one interview loop: easy-medium, medium, medium-hard. Nothing tells you
which technique applies; recognizing it is the exercise. Start the timer (60 min), read all three, then
solve them in order. Tests are grouped `TestProblemA`, `TestProblemB`, `TestProblemC` and stop at the
first failure.

## How to approach an unknown problem (UMPIRE)

1. **Understand.** Restate the problem in one sentence. Walk an example by hand and invent two edge
   cases (empty, all equal, no answer). Ask what the constraints are; here they are given.
2. **Match.** Read the constraints as a complexity budget: n ~ 10^5 means O(n) or O(n log n); a
   400x400 table means O(n·m) is fine; n <= 20 allows 2^n. Then ask what the input *shape* suggests
   (sorted? grid? dependencies? "minimum maximum"? "count the ways"?) and which family of the track
   fits.
3. **Plan.** Say the algorithm out loud in 3-5 steps and its complexity *before* coding. Check it
   against your hand example.
4. **Implement.** Small helpers, clear names, no cleverness you can't explain.
5. **Review.** Trace your code on the example and one edge case. Look for off-by-ones at both ends.
6. **Evaluate.** State time and space; mention what you'd change if the constraints grew.

Budget: ~10 min for A, ~20 for B, ~25 for C, and the rest for review. If you are stuck for 5 minutes,
write the brute force first: it gives you a correct baseline and often reveals the repeated work.

## Problem A: one studio, many requests

A recording studio receives booking requests `[start, end)` (half-open: a session ending at 5 and one
starting at 5 don't clash). The studio holds one session at a time. Return the maximum number of
requests it can accept.

```
[[1,4], [3,5], [0,6], [5,7], [8,9], [5,9]]  -> 3   (e.g. [1,4], [5,7], [8,9])
[[1,10], [2,3], [4,5]]                      -> 2
[]                                          -> 0
```

Constraints: up to 10^5 requests, `0 <= start < end <= 2·10^6`.

## Problem B: the extra cable

A cluster has `n` machines numbered `0..n-1`, initially unconnected. Technicians plug in cables one at
a time, in the order given; each cable links two machines (maybe the same machine twice). Return the
**first** cable that was useless because its two ends were already connected (directly or through
other machines), as the tuple it was given, or `None` if every cable joined two separate groups.

```
n = 3, [(0,1), (1,2), (0,2)]                 -> (0, 2)
n = 5, [(0,1), (1,2), (3,4), (2,0), (1,3)]   -> (2, 0)
n = 4, [(0,1), (2,3)]                        -> None
```

Constraints: `1 <= n <= 10^5`, up to `2·10^5` cables.

## Problem C: shuffled streams

Two log streams `a` and `b` were merged into one string `merged` by repeatedly taking the next character
from either stream, so each stream's own order is preserved. Given `a`, `b` and `merged`, return whether
`merged` could have been produced that way (using every character of both).

```
a = "aab", b = "axy", merged = "aaxaby"  -> True    (a a | x | a b | y)
a = "aab", b = "axy", merged = "abaaxy"  -> False
a = "ab",  b = "cd",  merged = "abc"     -> False   (lengths don't add up)
```

Constraints: `0 <= len(a), len(b) <= 400`.

## Your task (`exercise.py`)
- Problem A: `max_bookings(requests: list[list[int]]) -> int`
- Problem B: `first_redundant_cable(n: int, cables: list[tuple[int, int]]) -> tuple[int, int] | None`
- Problem C: `can_interleave(a: str, b: str, merged: str) -> bool`

Each problem's tests include a maximum-size input under a time limit.

## How this connects
This set draws on three different modules of the track. Which ones is the point: the followup
(after you pass) names each pattern and the clue in the statement that should have pointed to it.
