# Grep with precision

**Why.** `grep word` finds lines that contain *word anywhere*, which is usually too much. Real log
triage means saying exactly *where* and *what shape*: "the level field is ERROR", "a code with exactly
four digits".

**First principles**
- A regular expression describes a *shape* of text. Use `grep -E` (extended) so `+ ? {n} | ()` work
  without backslashes.
- Anchors: `^` start of line, `$` end of line. Without them a match can be anywhere.
- `.` any character, `[0-9]` a digit, `[^ ]` anything except a space, `x+` one or more, `x{4}`
  exactly four (but "four digits" also matches the first four of five; say what follows!).
- `(a|b)` alternation. `-i` ignores case *everywhere*, which may be too broad.

**Commands**
- `grep -E 'pattern' file`, `-v` invert, `-c` count, `-n` line numbers, `-o` only the match,
  `-r` recurse into directories, `-l` just filenames.
- Chain filters: `grep -E 'A' f | grep -v 'B'`. Order is preserved.
- Test patterns on a sample: `grep -E '...' file | head`.

## Mission
`/srv/app/app.log` lines look like:

```
2024-06-03T10:22:07 ERROR [worker-3] payment failed code=E1234 user=bob
```

Write to `~/errors` **every line (unchanged, in original order) that matches all of**:
- the **second field** (the level) is `ERROR` or `error` (not `INFO ... error ...`),
- it contains `code=E` followed by **exactly 4 digits** (`E123` and `E12345` don't count),
- it does **not** mention `healthcheck`.
