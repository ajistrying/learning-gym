# Minimum window substring and anagram positions

The two sliding-window shapes side by side: a **variable** window that grows and shrinks (minimum
window), and a **fixed** window that just slides (anagram positions).

## Minimum window substring

Find the shortest substring of `s` that contains every character of `t`, **with multiplicity**
(`t = "aab"` needs two a's). Brute force tries O(n^2) substrings. Sliding window:

- **Grow** the right edge until the window covers `t`.
- **Shrink** the left edge while it still covers `t`, recording each valid window.
- Repeat. Each edge only moves forward: O(n).

Validity is monotone: if `[l, r]` covers `t`, so does every bigger window. That is what makes the
"shrink until invalid, then grow again" loop correct.

**The bookkeeping trick: `formed`.** Comparing two counters each step costs O(alphabet). Instead keep

```
need     = Counter(t)                 what we need
have     = counts inside the window
formed   = number of distinct chars c with have[c] >= need[c]
covered  <=> formed == len(need)
```

`formed` changes only at the exact moment a count **crosses** its need: going up from `need-1` to
`need` (+1), or down from `need` to `need-1` (-1). Everything else is noise.

```
s = A D O B E C O D E B A N C     t = ABC   need = {A:1, B:1, C:1}
r=5  (C): formed 3. valid ADOBEC (best 6). drop A -> formed 2
r=10 (A): formed 3. valid DOBECODEBA, OBECODEBA, BECODEBA (B still 1: another B at 9),
          ECODEBA, CODEBA (all >= 6). drop C -> formed 2
r=12 (C): formed 3. valid ODEBANC, DEBANC, EBANC, BANC (best 4). drop B -> formed 2
answer BANC
```

Record only on **strictly** shorter windows: since windows are discovered in order of their right
edge, that keeps the leftmost window on ties.

## Anagram positions (fixed window)

All start indices where a permutation of `p` appears in `s`. Every candidate has length `m = len(p)`,
so there is no shrinking decision: add `s[i]`, remove `s[i - m]`, compare. With a bounded alphabet,
comparing two counters is O(26); you can also keep a `matches` counter exactly like `formed`.

```
s = c b a e b a b a c d     p = abc
    [c b a]           -> match at 0
          ...
                [b a c]   -> match at 6
```

## Your task (`exercise.py`)
1. `min_window(s: str, t: str) -> str`: the shortest substring of `s` containing every character of
   `t` with multiplicity; the **leftmost** one if several tie; `""` if none exists or `t` is empty.
2. `find_anagrams(s: str, p: str) -> list[int]`: every start index `i` where `s[i:i+len(p)]` is a
   permutation of `p`, ascending; `[]` if `p` is empty or longer than `s`.

Examples: `min_window("ADOBECODEBANC", "ABC") -> "BANC"`, `min_window("a", "aa") -> ""`,
`find_anagrams("cbaebabacd", "abc") -> [0, 6]`, `find_anagrams("abab", "ab") -> [0, 1, 2]`.

The tests use strings of 100,000 characters (and a 5,000-character `p`), so re-counting every
window times out.

## Interview variants
- "Permutation in string" (does any anagram occur?): find_anagrams returning a boolean.
- Smallest subarray containing all distinct values of the array: min_window with `t = set(s)`.
- Longest substring with at most k distinct characters: the variable window, but you maximize and
  shrink while the window is *invalid*.
- Minimum window *subsequence* (order matters): a different problem, usually DP or two scans.

## How this connects
This is the general sliding window from 19 (longest unique run) and 20 (shortest subarray sum) with
a richer validity check. The `formed` counter is the same idea as incrementally maintained state in
LRU caches and union-find: update a summary in O(1) at the moment something changes instead of
recomputing it. The fixed window comes back with a deque in sliding window maximum (62).
