# Decode: tr, base64, line endings

**Why.** Data arrives encoded: base64 in configs and tokens, Windows line endings in files from
colleagues, the occasional silly cipher in CTFs. Recognising and undoing these is a daily skill.

**First principles**
- `tr SET1 SET2` translates characters one-for-one from stdin to stdout (it never takes a filename):
  `tr 'a-z' 'A-Z' < f`. `tr -d SET` deletes characters, `tr -s ' '` squeezes repeats.
- **ROT13** rotates letters by 13 places, so applying it twice gives back the original:
  `tr 'A-Za-z' 'N-ZA-Mn-za-m'`.
- **base64** turns arbitrary bytes into safe text (`A-Z a-z 0-9 + /`, often ending in `=`).
  It is an *encoding*, not encryption. `base64 -d` reverses it.
- Line endings: Linux uses `\n`, Windows `\r\n`. The invisible `\r` breaks scripts and comparisons.
  `cat -A file` shows it as `^M$`; `file f` says "with CRLF line terminators".
- Peel layers in the reverse order they were applied, and look at the output after each step.

## Mission
1. `/srv/msg/secret.txt` was made by taking a sentence, applying **ROT13**, then **base64**.
   The sentence ends with `password is <something>`. Write just that password into `~/password`.
2. `/srv/msg/notes.txt` has Windows (CRLF) line endings. Write a copy with Unix line endings to
   `~/notes.txt` (identical otherwise).
