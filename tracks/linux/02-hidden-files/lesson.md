# Hidden in plain sight

**Why.** Config files, caches, SSH keys and git internals all live in "dotfiles". If you only ever
type `ls`, you never see them, and neither do your globs (`*` skips them too).

**First principles**
- A file is hidden only because its **name starts with `.`**. No special attribute, no magic.
  Directories can be hidden the same way, and a hidden directory can hold more hidden things.
- Every directory contains two special entries: `.` (itself) and `..` (its parent).
- `pwd` prints where you are; `cd -` jumps back to where you were; `cd` alone goes home (`~`).

**Commands**
- `ls -a` shows everything, `ls -A` everything except `.` and `..`, `ls -la` adds details.
- `tree -a /some/dir` draws the whole tree, dotfiles included.
- `find /dir -name '.*'` matches hidden *names*. `-path` matches against the **whole path**, so
  `-path '*/.*/*'` means "somewhere below a directory whose name starts with a dot".
- `cat file` prints a file. Quote patterns (`'.*'`) so the shell doesn't expand them first.

## Mission
`/srv/vault` is full of decoys. Several files contain a line like `TOKEN=...`, but only **one** of
them is real: the only file that is **hidden itself _and_ sits inside a hidden directory**
(at any depth below `/srv/vault`).

Write just the token value (the part after `TOKEN=`, nothing else) into `~/token`.
