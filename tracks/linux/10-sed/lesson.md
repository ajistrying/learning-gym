# Edit files with sed

**Why.** Changing one setting on fifty servers, or in a Dockerfile, or in CI: you can't open an
editor. `sed` (stream editor) applies edits non-interactively and repeatably.

**First principles**
- sed reads input line by line, runs your commands on each line, prints the result.
  `-i` edits the file **in place** instead of printing (`-i.bak` keeps a backup).
- `s/regex/replacement/` substitutes the first match on each line; add `g` for all matches.
  The delimiter can be anything: `s|/usr|/opt|`.
- Commands can take an **address** that selects lines: `/^debug/d` deletes lines starting with
  `debug`, `3d` deletes line 3, `/x/s/a/b/` substitutes only on lines matching `/x/`.
- `&` in the replacement means "what matched": `s/^debug/# &/` comments a line out.
- Regex gotchas: `.` is any character (escape it `\.`), `^` and `$` anchor, `[[:space:]]*` is
  "any amount of whitespace", `.*` is greedy.
- Several commands: `sed -i -e '...' -e '...' file`.
- Preview first without `-i`, diff against the original, then add `-i`.

## Mission
Edit `~/app.conf` in place so that:

1. The `port` line becomes `port = N`, where `N` is the number in `~/new_port`.
2. Every line that **starts with** `debug` is commented out by prefixing `# ` (hash, space).
   Lines that merely contain "debug" elsewhere stay as they are.
3. All **empty or whitespace-only** lines are removed.
4. Every `0.0.0.0` becomes `127.0.0.1`, without damaging anything else.

All other lines must be unchanged and keep their order.
