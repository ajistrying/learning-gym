# Palindromic substrings

**Why this pattern exists.** Palindrome questions are interview staples because they force you to pick
the right **subproblem shape**. So far states were prefixes (`dp[i]` = first `i` items). A palindrome is
a property of a **substring** `s[i..j]`, and it is defined from the inside out: `s[i..j]` is a
palindrome iff `s[i] == s[j]` and `s[i+1..j-1]` is one. That is **interval DP**: states are ranges,
and each range depends on a strictly smaller one.

## 1. Longest palindromic substring: expand around the center

Checking every substring is O(n²) substrings × O(n) per check = O(n³). Instead, grow palindromes from
their middle. Every palindrome has a center, and there are `2n - 1` of them:

```
 b   a   b   a   d          odd centers: on a character     ->  "bab", "aba"
   ^   ^   ^   ^            even centers: between two chars ->  "bb" in "cbbd"
```

From each center, widen `lo -= 1, hi += 1` while the ends match. The widening **reuses** the inner
answer for free: you only reach `s[lo..hi]` because `s[lo+1..hi-1]` already matched. O(n) per center,
O(n²) total, O(1) memory. Forgetting even centers is the classic bug (`"cbbd"` → `"bb"`).

## 2. Count palindromic substrings

Same loop: every successful widening step is one more palindrome. `"aaa"` → 6 (`a, a, a, aa, aa, aaa`;
substrings at different positions count separately).

## 3. Minimum cuts for a palindrome partitioning

Cut `s` so every piece is a palindrome, with as few cuts as possible: `"aab"` → `aa | b`, 1 cut. Two
tables work together: an **interval** table answers "is this piece a palindrome?", a **prefix** table
answers "best way to cut up to here".

```
+---------------- DP method ------------------------------------------------+
| State      pal[i][j] = s[i..j] (inclusive) is a palindrome                 |
|            cuts[j]   = fewest cuts so every piece of s[0..j] is a pal.     |
| Transition pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i+1][j-1])        |
|            cuts[j]   = min over i <= j with pal[i][j] of                   |
|                        0 if i == 0 else cuts[i-1] + 1   (last piece i..j)  |
| Base       length 1 and 2 ranges need no inner check (j - i < 2)           |
| Order      j outer (left to right), i inner: pal[i+1][j-1] is column j-1,  |
|            cuts[i-1] is an earlier end; both already done                  |
| Answer     cuts[n-1] (0 for the empty string)                              |
| Space      O(n^2) for pal; O(n) if palindromes come from center expansion  |
+---------------------------------------------------------------------------+
```

The interval table, filled for `s = "aab"` (row i, column j; only `i <= j` is used):

```
        j=0 j=1 j=2           cuts: j=0 "a"   -> 0
 i=0     T   T   F                  j=1 "aa"  -> 0   (pal[0][1])
 i=1         T   F                  j=2 "aab" -> cuts[1] + 1 = 1   (last piece "b")
 i=2             T
```

**Interval order in general.** `pal[i][j]` needs `pal[i+1][j-1]`, one step "down-left" in the table.
Any order that finishes shorter intervals first works: by increasing length, or `i` from `n-1` down to
`0` with `j` going up, or (as above) `j` going up with any `i`. Pick the one that also suits the second
table.

## Your task (`exercise.py`)
1. `longest_palindrome(s) -> str`: a longest palindromic substring (if several tie, any one).
   `longest_palindrome("") == ""`.
2. `count_palindromes(s) -> int`: number of palindromic substrings, counted by position.
3. `min_palindrome_cuts(s) -> int`: fewest cuts so every piece is a palindrome. `""` and palindromes → 0.

Examples: `longest_palindrome("babad")` is `"bab"` or `"aba"`, `longest_palindrome("cbbd") == "bb"`,
`count_palindromes("aaa") == 6`, `min_palindrome_cuts("aab") == 1`, `min_palindrome_cuts("abcbm") == 2`.
The tests use strings of 4,000 characters for 1 and 2 (O(n³) brute force takes seconds) and 500 for 3.

## Interview variants
- **Palindrome partitioning (list them all)**: backtracking, using the `pal` table for O(1) checks.
- **Longest palindromic subsequence** (characters may be skipped): interval DP
  `lps[i][j] = lps[i+1][j-1] + 2 if s[i] == s[j] else max(lps[i+1][j], lps[i][j-1])`; equals the LCS of
  `s` and `reversed(s)` (see 40).
- **Minimum insertions to make a palindrome**: `n - lps`.
- **Valid palindrome with one deletion**: two pointers; on the first mismatch try skipping either side.
- **O(n) longest**: Manacher's algorithm (rarely expected; mention it exists).

## How this connects
- 36-39 used prefix states; here the state is an **interval**, and the order is "shorter first".
- 40 (edit distance / LCS) also filled a 2D table from neighbors; longest palindromic **subsequence** is
  literally LCS of a string with its reverse.
- 74 (word break) is the same prefix DP as `cuts[j]`: "the last piece is a valid word / a palindrome".
  Swap the dictionary lookup for the `pal` table and min cuts is word break with a minimum.
- 72 (LIS) and this one both show the same move: a slow check (O(n) per substring) becomes O(1) because
  the table already holds the inner answer.
