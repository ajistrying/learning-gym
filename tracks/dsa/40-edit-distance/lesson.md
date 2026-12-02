# Edit distance and longest common subsequence

**Why this pattern exists.** Spell checkers ("did you mean...?"), `diff`, DNA alignment and fuzzy search
all compare two sequences. Comparing them means choosing, at each step, how to line up characters:
exponentially many alignments. DP over **prefixes** tames it: `dp[i][j]` describes the first `i`
characters of `a` and the first `j` of `b`, and each cell depends only on three neighbors.

**Longest common subsequence (LCS).** A subsequence keeps order but may skip characters (`"ace"` is a
subsequence of `"abcde"`).

```
if a[i-1] == b[j-1]:  dp[i][j] = dp[i-1][j-1] + 1          # use the match
else:                 dp[i][j] = max(dp[i-1][j], dp[i][j-1]) # drop a char from a or from b
dp[0][*] = dp[*][0] = 0                                     # empty prefix: nothing in common
```

**Edit distance (Levenshtein).** Minimum single-character inserts, deletes and replaces turning `a`
into `b`.

```
if a[i-1] == b[j-1]:  dp[i][j] = dp[i-1][j-1]                # free
else: dp[i][j] = 1 + min(dp[i-1][j],      # delete a[i-1]
                         dp[i][j-1],      # insert b[j-1]
                         dp[i-1][j-1])    # replace
dp[i][0] = i   (delete everything)     dp[0][j] = j   (insert everything)
```

```
      ""  s  i  t
  ""   0  1  2  3
  k    1  1  2  3
  i    2  2  1  2
  t    3  3  2  1      "kit" -> "sit": 1 edit
```

**Fill order:** row by row; each cell needs left, up and up-left, all done already. Two rows suffice
for the number alone.

## Your task (`exercise.py`)
1. `lcs_length(a, b) -> int`: length of the longest common subsequence.
   `lcs_length("abcde", "ace") == 3`, `lcs_length("abc", "def") == 0`.
2. `edit_distance(a, b) -> int`: Levenshtein distance.
   `edit_distance("kitten", "sitting") == 3`, `edit_distance("", "abc") == 3`,
   `edit_distance("flaw", "lawn") == 2`.

The tests compare strings of 600 characters within 2 seconds: exponential recursion times out, and
even memoized recursion goes up to 1,200 calls deep, past Python's recursion limit. Fill the table.
