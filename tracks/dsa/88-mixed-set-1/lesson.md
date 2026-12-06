# Mixed set 1

Three unrelated problems, as in one interview loop: easy-medium, medium, medium-hard. Nothing tells you
which technique applies; recognizing it is the exercise. Start the timer (45 min), read all three, then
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

Budget: ~8 min for A, ~15 for B, ~17 for C, and the rest for review. If you are stuck for 5 minutes,
write the brute force first: it gives you a correct baseline and often reveals the repeated work.

## Problem A: one typo away

A user typed a word that should read the same forwards and backwards, but they may have hit one extra
key. Given `s`, return `True` if `s` is a palindrome after deleting **at most one** character.

```
"racecar"  -> True   (already one)
"abca"     -> True   (delete "b" or "c")
"abc"      -> False
```

Constraints: `0 <= len(s) <= 2·10^5`, any characters.

## Problem B: price spans

A trading screen shows, for each day, how many consecutive days *ending today* had a price less than
or equal to today's price (today included). Given the daily prices, return the list of spans.

```
prices  100  80  60  70  60  75  85
spans     1   1   1   2   1   4   6
```

The 75 covers itself, 60, 70 and 60 (4 days); 85 covers everything back to (not including) the 100.

Constraints: `0 <= len(prices) <= 2·10^5`, prices are ints up to 10^9.

## Problem C: the lost alphabet

You recovered a dictionary from a language that uses lowercase Latin letters in an unknown order. The
words are sorted according to that order (the usual dictionary rule: compare at the first differing
letter; a word comes before any longer word it is a prefix of). Return a string containing every letter
that appears in the words exactly once, in an order consistent with the dictionary. If several orders
fit, return any. If **no** order fits, return `""`.

```
["wrt", "wrf", "er", "ett", "rftt"]  -> "wertf"
["z", "x", "z"]                     -> ""     (z before x and x before z)
["abc", "ab"]                        -> ""     (a word can't come before its own prefix)
```

Constraints: up to 2·10^4 words, each 1..30 letters, so up to ~10^6 characters in total.

## Your task (`exercise.py`)
- Problem A: `almost_palindrome(s: str) -> bool`
- Problem B: `price_spans(prices: list[int]) -> list[int]`
- Problem C: `alphabet_order(words: list[str]) -> str`

Each problem's tests include a maximum-size input under a time limit.

## How this connects
This set draws on three different modules of the track. Which ones is the point: the followup
(after you pass) names each pattern and the clue in the statement that should have pointed to it.
