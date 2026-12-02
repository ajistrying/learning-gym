# Streams and redirection

**Why.** Every program has two output channels. Logging, cron jobs and CI all depend on sending the
right one to the right place, and on noticing when a command failed.

**First principles**
- Each process starts with three open file descriptors: **0 stdin**, **1 stdout** (normal output),
  **2 stderr** (errors, diagnostics). Your terminal shows 1 and 2 mixed, so they *look* the same.
- `>` redirects fd 1 to a file (truncating it), `>>` appends. `2>` redirects fd 2. `<` feeds a file to stdin.
- `2>&1` makes fd 2 point **wherever fd 1 points at that moment**. Order matters: redirections are
  processed left to right.
- `/dev/null` swallows anything: `cmd 2>/dev/null`.
- Every command exits with a status: `0` = success, anything else = failure. `$?` holds the status
  of the last command, and it is overwritten by the very next command (even `echo`).
- `|` connects stdout of one command to stdin of the next (stderr is **not** piped).
  `tee file` copies its stdin to a file *and* to stdout, so you can watch and save.

**Commands**
```
cmd > out.txt 2> err.txt      # split
cmd > all.txt 2>&1            # together, in order
cmd; echo $?                  # exit status
cmd 2>&1 | tee all.txt        # see it and save it
```

## Mission
The program `noisy` (already on your PATH) writes to both streams and exits with a non-zero code.
Run it and produce:

1. `~/out.txt`: **only** its stdout.
2. `~/err.txt`: **only** its stderr.
3. `~/both.txt`: both streams together, in one file.
4. `~/exit.txt`: its exit status (just the number).
