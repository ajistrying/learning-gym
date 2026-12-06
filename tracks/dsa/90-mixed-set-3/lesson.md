# Mixed set 3

Three unrelated problems, as in one interview loop: easy-medium, medium, medium-hard. Nothing tells you
which technique applies; recognizing it is the exercise. Start the timer (55 min), read all three, then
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

Budget: ~10 min for A, ~15 for B, ~25 for C, and the rest for review. If you are stuck for 5 minutes,
write the brute force first: it gives you a correct baseline and often reveals the repeated work.

## Problem A: the busy stretch

An access log lists the user id of each request in time order. Find the longest stretch of
**consecutive** requests that involves at most `k` different users and return its length.

```
log = ["ana", "bo", "ana", "cy", "cy", "bo", "cy"]
k = 2  -> 4   ("cy", "cy", "bo", "cy")
k = 1  -> 2
k = 0  -> 0
```

Constraints: `0 <= len(log) <= 2·10^5`, ids are hashable, `0 <= k <= 10^5`.

## Problem B: secret digits

A message of letters was encoded as numbers, `A -> 1`, `B -> 2`, ..., `Z -> 26`, and the numbers were
written next to each other with no separators. Given the digit string, return how many different
letter messages could have produced it, **modulo `MOD = 1_000_000_007`** (provided in `exercise.py`).
A code never has a leading zero, so `"06"` is not `F`.

```
"12"   -> 2   (AB, L)
"226"  -> 3   (BBF, BZ, VF)
"10"   -> 1   (J)
"06"   -> 0
"100"  -> 0
```

Constraints: `1 <= len(digits) <= 10^5`, only `0-9`.

## Problem C: easiest hike

A hiker crosses a grid of heights from the top-left cell to the bottom-right one, moving up, down, left
or right. The **effort** of a route is the largest absolute height difference between two consecutive
cells on it. Return the minimum effort over all routes.

```
1 2 2
3 8 2
5 3 5   -> 2   (1 -> 3 -> 5 -> 3 -> 5: steps of 2, 2, 2, 2)
```

Constraints: grid up to 100 x 100, heights `0..10^6`. A 1x1 grid needs no effort.

## Your task (`exercise.py`)
- Problem A: `longest_stretch(log: list, k: int) -> int`
- Problem B: `decode_count(digits: str) -> int`
- Problem C: `least_effort(heights: list[list[int]]) -> int`

Each problem's tests include a maximum-size input under a time limit.

## How this connects
This set draws on three different modules of the track. Which ones is the point: the followup
(after you pass) names each pattern and the clue in the statement that should have pointed to it.
