# Mixed set 2

Three unrelated problems, as in one interview loop: easy-medium, medium, medium-hard. Nothing tells you
which technique applies; recognizing it is the exercise. Start the timer (50 min), read all three, then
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

Budget: ~10 min for A, ~15 for B, ~20 for C, and the rest for review. If you are stuck for 5 minutes,
write the brute force first: it gives you a correct baseline and often reveals the repeated work.

## Problem A: longest unbroken run

Ticket numbers were handed out over a day and logged in no particular order. Return the length of the
longest group of numbers that are **consecutive integers** (`x, x+1, ..., x+k-1`) all present in the
log. Duplicates may appear and count once.

```
[100, 4, 200, 1, 3, 2]  -> 4   (1, 2, 3, 4)
[1, 2, 2, 3]            -> 3
[]                      -> 0
```

Constraints: `0 <= len(nums) <= 2·10^5`, values are ints with `|v| <= 2·10^9`. Aim for O(n).

## Problem B: outbreak

A data centre floor is a grid of strings: `'#'` an infected server, `'o'` a healthy server, `'.'` an
empty tile. Every minute, each infected server infects its healthy neighbours up, down, left and right
(all at the same time). Return the number of minutes until no healthy server is left, `0` if there are
none to begin with, or `-1` if some can never be reached.

```
#oo
oo.
.oo   ->    4    (the bottom-right server is reached last)

#oo
.oo
o.o   ->    -1   (bottom-left server is cut off)
```

Constraints: grid up to 300 x 300, rows all the same length.

## Problem C: burning discs

A playlist of `tracks` (lengths in seconds, in a fixed order) must be split across at most `discs`
discs. Each disc holds a **contiguous** run of tracks, order unchanged, and every track goes on exactly
one disc. All discs get the same capacity, so you need the smallest capacity that works: return the
minimum possible value of the longest disc's total length.

```
tracks [7, 2, 5, 10, 8], discs 2  -> 18   ([7,2,5] [10,8])
tracks [1, 2, 3, 4, 5],  discs 2  -> 9    ([1,2,3] [4,5])
tracks [3, 1],           discs 10 -> 3
```

Constraints: `1 <= len(tracks) <= 10^5`, `1 <= track <= 10^4`, `1 <= discs <= 10^5`.

## Your task (`exercise.py`)
- Problem A: `longest_consecutive_run(nums: list[int]) -> int`
- Problem B: `minutes_to_infect(grid: list[str]) -> int`
- Problem C: `min_disc_length(tracks: list[int], discs: int) -> int`

Each problem's tests include a maximum-size input under a time limit.

## How this connects
This set draws on three different modules of the track. Which ones is the point: the followup
(after you pass) names each pattern and the clue in the statement that should have pointed to it.
