# Word break

**Why this pattern exists.** Splitting text into known tokens: hashtags (`#throwbackthursday`), URLs and
domain names, languages written without spaces, tokenizers. It is the cleanest example of **DP over
prefixes** of a string, and of how memoized recursion and a bottom-up table are the same algorithm.

## Recursion first, then see the overlap

"Can `s[i:]` be split?" Try every word that starts at `i`, recurse on what's left.

```
s = "aaaab", words = [a, aa]
split(0)
├── "a"  -> split(1)
│          ├── "a"  -> split(2) ...
│          └── "aa" -> split(3) ...     <- split(3) again
└── "aa" -> split(2)                    <- split(2) again
           ├── "a"  -> split(3) ...     <- and again
           └── "aa" -> split(4) -> fails at 'b'
```

There are only `n + 1` distinct suffixes but exponentially many paths to them. Memoize on `i`
(`@cache`) and it's polynomial. That is top-down DP. Bottom-up is the same thing filled in order:

```
+---------------- DP method ------------------------------------------------+
| State      ok[i] = s[:i] (the first i characters) splits into words        |
| Transition ok[i] = any(ok[i - len(w)] and s[i - len(w):i] == w             |
|                        for each word w)                                    |
| Base       ok[0] = True (the empty prefix needs no words)                  |
| Order      i = 1 .. n; ok[i] reads only smaller indices                    |
| Answer     ok[n]                                                           |
| Space      O(n); you need every earlier ok[j] (a word can be long)         |
+---------------------------------------------------------------------------+

s = "leetcode", words = {leet, code}
i:   0 1 2 3 4 5 6 7 8
ok:  T F F F T F F F T     ok[4]: "leet" & ok[0];  ok[8]: "code" & ok[4]
```

**Make the inner loop cheap.** Put words in a `set` and loop over the distinct word **lengths**, not over
every split point `j < i`: with few lengths that's much less work, and the check is a slice + hash.

**Top-down vs bottom-up here.** Memoized recursion is often quicker to write in an interview and only
visits reachable suffixes, but recursion depth is `n` (Python's default limit is 1000). The table has no
depth limit. Say this trade-off out loud.

## All segmentations

Returning every sentence is backtracking: at `i`, try each word that starts there, recurse. The danger
is the dead end: on `"aaaa...ab"` there are millions of partial splits, and each one dies only at the
`b`. Fix: compute a **suffix** table first, `good[i]` = "`s[i:]` can be split", right to left with
`good[n] = True`. Then only step from `i` to `j` when `s[i:j]` is a word **and** `good[j]`. Every
branch you enter now ends in at least one answer, so the work is proportional to the output.

The output itself can be exponential (`"aaaa"` with words `a, aa, aaa, aaaa` has 8 splits; 40 a's has
billions), which is why this half only promises "small input".

## Your task (`exercise.py`)
`words` is a list of non-empty strings (may contain duplicates); each word may be used any number of
times.
1. `can_break(s, words) -> bool`: can `s` be split into a sequence of words? `can_break("", w) is True`.
2. `all_breaks(s, words) -> list[str]`: every way to split `s`, each as the words joined by single
   spaces, **sorted**, no duplicates. `all_breaks("", w) == [""]` (one split: no words); impossible
   gives `[]`.

Examples: `can_break("leetcode", ["leet", "code"]) is True`,
`can_break("catsandog", ["cats", "dog", "sand", "and", "cat"]) is False`,
`all_breaks("catsanddog", ["cat", "cats", "and", "sand", "dog"]) == ["cat sand dog", "cats and dog"]`.
The tests time-limit a 400-character string (exponential recursion fails) and an `all_breaks` input
that is a dead end after millions of partial splits.

## Interview variants
- **Minimum number of words** (or "fewest spaces"): `best[i] = 1 + min(best[i - len(w)])`, coin change
  over a string.
- **Concatenated words** (which words in a list are made of 2+ other words): run `can_break` on each
  word against the others; sort by length so the dictionary only holds shorter ones.
- **Big dictionary**: put words in a trie (09) and walk it from each `i` instead of slicing per length.

## How this connects
- 36 (climbing stairs): `ok[i]` from `ok[i - len(w)]` is stairs where the allowed step sizes are word
  lengths and a step is only legal if the right word sits there.
- 38 (coin change): same shape; "fewest words" is literally `min_coins` with words as coins.
- 30/31 (permutations, combination sum): `all_breaks` is the same backtracking, plus a DP table to cut
  branches that cannot succeed.
- 40 (edit distance) did DP over prefixes of two strings; this is prefixes of one string.
