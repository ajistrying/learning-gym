# Longest run without repeats

**Why this pattern exists.** "Best contiguous stretch with some property" problems have O(n^2)
candidate substrings. But when the property is **monotone** (if a window is valid, every smaller
window inside it is valid too), you never need to restart. Keep a window `[left, right]`, grow the
right edge one step at a time, and only move the left edge forward to restore validity. Each index
enters and leaves the window at most once: O(n). That is the **sliding window**.

```
s = a b c b d e
    [a b c]        valid, length 3
    next is b: the old b is at index 1 -> left jumps to 2
          [c b]    valid again
          [c b d e] length 4  <- best
```

**The bookkeeping.** Keep `last_seen[ch] = most recent index of ch`. When the new character was last
seen *inside* the current window (`last_seen[ch] >= left`), jump `left` to `last_seen[ch] + 1`.
The check `>= left` matters: an old occurrence that has already slid out of the window is irrelevant.

```
"abba": at the final a, last_seen[a] = 0, but left is already 2 -> do not move left back.
```

**General shape** (you will reuse it):

```
left = 0
for right, x in enumerate(items):
    add x to the window state
    while window is invalid: remove items[left], left += 1
    update the best answer with the window [left, right]
```

## Your task (`exercise.py`)
`longest_unique(s: str) -> int`: length of the longest substring of `s` in which no character
appears twice.

Examples: `"abcbde" -> 4` (`"cbde"`), `"aaaa" -> 1`, `"" -> 0`, `"abba" -> 2`, `"dvdf" -> 3`.

It must run in linear time: the tests use a 50,000-character string.
