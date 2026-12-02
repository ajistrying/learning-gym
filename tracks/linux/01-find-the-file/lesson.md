# Find the big file

**Why.** Disks fill up, logs hide in odd places. `find` walks a directory tree and filters by name,
type, size, owner, age... and can act on what it finds.

**First principles**
- `find <where> <tests...>`: every test must match. `-type f` = regular file.
- `-size +1M` bigger than 1 MiB. `-user alice` owned by alice. `-name '*.log'` glob on the name.
- Errors like "Permission denied" go to stderr: silence them with `2>/dev/null`.

## Mission
Somewhere under `/srv/archive` there is exactly **one regular file larger than 1 MiB owned by the
user `alice`**. Copy it to `~/found` (that exact path: a file, not a directory).
