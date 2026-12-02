# Bulk actions with xargs

**Why.** Pipes carry text, but many commands (`mv`, `rm`, `chmod`) want **arguments**, not stdin.
`xargs` is the adapter: it reads items from stdin and runs a command with them as arguments.

**First principles**
- `printf 'a\nb\n' | xargs rm` runs `rm a b`. xargs batches many items into few commands, which is
  far faster than one process per file.
- By default xargs splits on **any whitespace** (and interprets quotes), so names with spaces fall
  apart. Fix: separate items with the NUL byte and tell xargs: `-0`.
  - `find ... -print0 | xargs -0 cmd`
  - `grep -lZ pattern files | xargs -0 cmd` (`-l` list matching files, `-Z` NUL-terminate them)
- The items go at the **end** of the command. When the target must be elsewhere, use a flag that
  names it first (`mv -t dest`, `cp -t dest`) or `-I{}` to place each item: `xargs -0 -I{} mv {} dest/`
  (one command per item, slower).
- `-n 10` at most 10 items per command; `-P 4` run 4 in parallel; `-r` don't run if input is empty.
- Dry run: put `echo` in front of the command: `... | xargs -0 echo mv -t dest`.

## Mission
`~/inbox` has about 150 message files, many with spaces in their names. Create `~/urgent` and move
into it **every file in `~/inbox` whose content contains the uppercase word `URGENT`**.
Files that only say "urgent" in lowercase stay in the inbox. Don't lose any file.
