# Services without systemd: background, nohup, pidfiles

**Why.** On a normal server `systemctl start foo` handles this. But **this sandbox is a container**:
PID 1 here is just `sleep infinity`, not systemd. systemd must be PID 1 and needs privileges
containers usually don't get, so `systemctl` doesn't work here (same in most Docker images and CI
runners). Underneath, a service is just a long-running process you can find again later, and you
can build that by hand.

**First principles**
- `cmd &` runs `cmd` in the background; `$!` is its PID. `jobs` lists your shell's jobs,
  `fg %1` brings one back, Ctrl-Z then `bg` sends a running one to the background.
- Background jobs still belong to your terminal session. When the terminal goes away the process
  gets **SIGHUP** and usually dies. Two ways to detach:
  - `nohup cmd > log 2>&1 &` makes it ignore SIGHUP;
  - `setsid cmd > log 2>&1 < /dev/null &` puts it in a brand new session with no terminal.
  - Careful: in an interactive shell `setsid` **forks** (a background job is already a process
    group leader), so `$!` is setsid's own short-lived PID, not the command's. With setsid, find
    the real PID afterwards (`pgrep -x name`); with nohup, `$!` is correct.
- Redirect output to a log file, or it is lost (or lands in `nohup.out`).
- A **pidfile** stores the PID so other tools can find the service:
  `echo $! > ~/app.pid`, then later `kill "$(cat ~/app.pid)"`. Check it's really alive with
  `kill -0 "$(cat ~/app.pid)"` or `ps -p`, because a stale pidfile may point to a dead or reused PID.
- That's exactly what init scripts did before systemd, and what `start-stop-daemon` automates.

## Mission
`/usr/local/bin/tickd` is a tiny daemon that prints a tick every second. Run it as a "service":

1. Running in the background, **detached** so it survives your shell closing (nohup or setsid).
2. Its stdout and stderr go to `~/tickd.log`.
3. `~/tickd.pid` contains the PID of the **tickd process itself**.
