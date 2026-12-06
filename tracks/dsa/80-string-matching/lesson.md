# String matching: KMP and Rabin-Karp

**Why this exists.** "Find every occurrence of `pattern` (length m) in `text` (length n)." Comparing the
pattern at every start costs O(n·m) in the worst case: `text = "aaaa...a"`, `pattern = "aa...aba...a"`
matches almost all the way at every position. Two classic O(n + m) answers attack the waste from
different sides.

### KMP: never re-read text you already matched

**Prefix function.** `pi[i]` = length of the longest proper prefix of `s[:i+1]` that is also a suffix
of it.

```
s    a b c a b c d          s    a a b a a a b
pi   0 0 0 1 2 3 0          pi   0 1 0 1 2 2 3
```

Compute it left to right. Let `k = pi[i-1]` (the current border). If `s[i] == s[k]`, the border grows:
`pi[i] = k + 1`. If not, fall back to the next shorter border `k = pi[k-1]` and try again; stop at 0.
Each step either extends `k` by one or shrinks it, so the total work is O(n) amortized.

**Searching.** Run the same loop over the text with `k` = "how many pattern characters are matched
right now". On a mismatch fall back with `k = pi[k-1]` instead of restarting from 0. When `k == m`,
record a match at `i - m + 1` and continue from `k = pi[m-1]` (so overlapping matches are found).
(Equivalent trick: prefix function of `pattern + "\0" + text`.)

### Rabin-Karp: compare numbers, not strings

Treat a window as a number in base `B` modulo a big prime `M`:
`h(s) = (ord(s[0])·B^(m-1) + ... + ord(s[m-1])) mod M`. Sliding the window right by one is O(1):

```
h_next = ((h - ord(out) * B^(m-1)) * B + ord(in)) mod M
```

Only when `h(window) == h(pattern)` do you compare the actual strings. Different strings can share a
hash (**collision**), so the check is mandatory; with a 61-bit prime collisions are rare, so expected time
is O(n + m). The tests pass tiny moduli (even `mod=1`, where everything collides) to make sure you verify.
Python ints never overflow, but keep values reduced `% mod` or they grow without bound.

Rabin-Karp's strength is flexibility: compare many patterns at once (put their hashes in a set), or
compare substrings of the same string in O(1), which is what the stretch uses.

### Stretch: longest repeated substring

If some substring of length L occurs twice, so does one of length L-1, so "a repeat of length L
exists" is **monotone**: binary search L (25, 26). Checking one L: roll a hash over every window of
length L, keep `hash -> first start` in a dict, and verify a hit by comparing the actual substrings.
O(n log n) expected. (Suffix arrays solve it in O(n log n) deterministically; not needed here.)

## Your task (`exercise.py`)
Patterns are non-empty. Results are lists of start indices in increasing order, overlapping matches
included. No `str.find`/`index`/`count`/`startswith`, no `re`.
- `prefix_function(s) -> list[int]`.
- `kmp_search(text, pattern) -> list[int]` using the prefix function.
- `rabin_karp_search(text, pattern, base=911_382_323, mod=2**61 - 1) -> list[int]`: a rolling hash
  with exactly these parameters, verifying every hash match.
- Stretch, optional: `longest_repeated_substring(s) -> str`, a longest substring occurring at least
  twice (occurrences may overlap), `""` if none; any one if several tie. Its tests are skipped while it
  raises `NotImplementedError`.

Tests include a 1,000,000-character text with a 100,000-character near-match pattern under a time limit.

## How this connects
The KMP fallback `k = pi[k-1]` is the same amortized argument as the monotonic stack (**24**): each
character pushes `k` up once, so it can only fall that much in total. The prefix function is a tiny DP
on the string (**36**). Rabin-Karp is hashing (**06**) applied to sliding windows (**19**), and the
stretch is binary search on the answer (**25**, **26**). For many patterns at once, a trie (**09**) with
failure links (Aho-Corasick) generalizes KMP.
