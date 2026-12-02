# Environment variables and PATH

**Why.** "Command not found" after installing something, a tool that ignores your API key, a cron
job that behaves differently from your terminal: all of these are environment problems.

**First principles**
- Every process has an **environment**: a list of `NAME=value` strings, copied from its parent at
  start. Changing it later in the parent doesn't affect children already running.
- In bash, `X=1` sets a shell variable. `export X=1` also puts it in the environment of every
  command started from now on. `printenv X` (a separate program) only sees exported variables.
- `PATH` is a colon-separated list of directories. When you type `greet`, the shell tries each
  directory in order and runs the first `greet` it finds. `type -P greet` / `which greet` tell you
  which one wins.
- Changes typed into a shell die with it. To make them permanent for interactive shells, put them
  in `~/.bashrc` (read by every new interactive bash). Then `source ~/.bashrc` or open a new shell.
- Never write `PATH=/opt/gym/bin` alone: that *replaces* the list and `ls` disappears. Extend it:
  `export PATH="$PATH:/opt/gym/bin"`.
- `$(cat file)` substitutes a command's output, handy for reading a value from a file.

## Mission
Configure `~/.bashrc` so that in **every new interactive shell** of learner:

1. `greet` runs `/opt/gym/bin/greet` (add that directory to `PATH`, keeping all existing entries,
   so `ls` and friends still work).
2. The environment variable `GYM_TOKEN` is **exported** (visible to child programs) and holds the
   contents of `/srv/env/token`.
