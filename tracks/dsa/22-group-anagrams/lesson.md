# Group anagrams

**Why this pattern exists.** "Which items belong together?" Comparing every pair of items is O(n^2).
A hash map can group in one pass if you can compute a **canonical key**: a value that is the same for
items that belong together and different otherwise. Then grouping is just
`groups[key(item)].append(item)`.

For anagrams ("listen", "silent", "enlist") the canonical key can be:
- the **sorted letters**: `"eilnst"` for all three. Simple, costs O(L log L) per word;
- or a **letter-count signature**, such as a tuple of 26 counts. O(L) per word, but only for
  lowercase `a`-`z`. This exercise is case-sensitive and the tests include uppercase letters, so a
  26-slot count breaks on them; use the sorted letters (or a count over every character).

```
"eat" -> "aet"  \
"tea" -> "aet"   >-- group ["eat", "tea", "ate"]
"ate" -> "aet"  /
"tan" -> "ant"  ---- group ["tan", "nat"]
"nat" -> "ant"
"bat" -> "abt"  ---- group ["bat"]
```

**Keys must be hashable.** Lists are not; strings and tuples are.

**Order.** Python dicts remember insertion order. If you insert a group the first time you meet its
key, iterating the dict gives groups in order of their first appearance, with no extra sorting.

This "canonical key" trick generalizes: group points by slope, group files by content hash, group
log lines by a template with the numbers stripped out.

## Your task (`exercise.py`)
`group_anagrams(words) -> list[list[str]]`
- Two words are anagrams if they use exactly the same letters with the same counts (case-sensitive,
  the empty string is a word too).
- Return the groups in order of each group's first appearance in `words`; inside a group, keep the
  input order. Duplicate words stay as duplicates.

Example: `["eat", "tea", "tan", "ate", "nat", "bat"]` ->
`[["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]`.

The tests include 100,000 words, so comparing pairs of words will time out.
