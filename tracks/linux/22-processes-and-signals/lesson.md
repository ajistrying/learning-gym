# Processes and signals

**Why.** Runaway jobs eat CPU, hung programs ignore you, daemons need a nudge to reload config.
All of that is done by finding a process and sending it the right **signal**.

**First principles**
- Every running program is a **process** with a PID, a parent (PPID), an owner and a command name.
- Inspect: `ps aux` (everything), `ps -ef --forest` (tree), `ps -o pid,stat,pcpu,comm -u learner`,
  `top` (live; `P` sorts by CPU, `q` quits), `pgrep -a name` (PIDs + command lines).
- A **signal** is a small asynchronous message to a process. The useful ones:
  - `SIGTERM` (15, the default of `kill`): "please exit". Can be caught or ignored.
  - `SIGKILL` (9): kernel removes the process. Cannot be caught. No cleanup, so last resort.
  - `SIGHUP` (1): "your terminal hung up"; by convention daemons **reload config** on it.
  - `SIGINT` (2): what Ctrl-C sends. `SIGSTOP`/`SIGCONT` pause/resume (Ctrl-Z, `fg`, `bg`).
- `kill -TERM 1234`, `kill -9 1234`, `kill -HUP 1234`; by name: `pkill -x name` (exact name),
  `pkill -HUP -x name`. Check afterwards with `pgrep -x name` or `ps`.
- Programs decide what to do with catchable signals: in bash, `trap 'cleanup' TERM`.
- A process shown with state `Z` (zombie) has already exited; it's just waiting for its parent to
  collect its status. It uses no CPU and can't be killed further.

## Mission
Three programs are running as learner (find them with `ps`/`top`):

1. `hog` is burning CPU: stop it.
2. `stubborn` ignores polite requests: make sure it is gone.
3. `reloader` must **keep running**, but it needs to reload its config: send it **SIGHUP**
   (it logs each reload to `/tmp/reloader.log`).
