# Robust scripts: functions, arguments, strict mode

**Why.** By default bash keeps going after errors, treats typos in variable names as empty strings,
and hides failures inside pipelines. Scripts that run unattended need to fail **loudly and early**.

**First principles**
- Arguments: `$1`, `$2`, ... `$#` is how many, `"$@"` is all of them (quoted, one word each),
  `$0` is the script's name.
- Functions: `usage() { echo "usage: $0 SRC DEST" >&2; }` then call `usage`. Inside, arguments are
  again `$1`...; `return N` sets its status; `local x` scopes a variable.
- `>&2` sends a message to **stderr**, where errors belong (stdout is for results other programs
  might parse).
- Strict mode, the first line after the shebang:
  - `set -e` exit as soon as a command fails (non-zero status, outside `if`/`||`/`&&`).
  - `set -u` using an unset variable is an error.
  - `set -o pipefail` a pipeline fails if any part fails.
- Validate input before doing anything: wrong number of arguments -> usage and exit 2 (the
  convention for "you called me wrong"); bad input -> message and exit 1.
- `dirname`/`basename` split paths. `mkdir -p` is idempotent.
  `tar -czf out.tar.gz -C parent name` archives `parent/name` stored as `name/...`.

## Mission
Write an executable `~/bin/backup.sh SRC DEST` that:
- has `set -euo pipefail` near the top and defines a function named `usage`;
- with **wrong number of arguments**: calls `usage`, which prints a line containing `usage` to
  **stderr**; exits **2**; prints nothing to stdout;
- if `SRC` is not a directory: error message to stderr, exit **1**;
- otherwise creates `DEST` if needed, writes `DEST/<basename of SRC>.tar.gz` whose entries start
  with `<basename of SRC>/`, prints that archive path to stdout, exits 0.
