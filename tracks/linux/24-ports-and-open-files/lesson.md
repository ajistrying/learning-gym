# Who's listening? Who has it open?

**Why.** "Address already in use", "device or resource busy", "disk full but du disagrees": all
are answered by mapping **ports and files back to processes**.

**First principles**
- In Linux, sockets and files are both **file descriptors** a process holds open. The kernel
  exposes them under `/proc/<pid>/fd/`. Tools just read that.
- `ss` (socket statistics, the modern `netstat`):
  - `ss -ltn` **l**istening **t**cp sockets, **n**umeric ports. Add `-p` for the owning process
    (needs `sudo` for other users' processes). `-H` drops the header. `-u` for UDP.
  - The "Local Address:Port" column (`127.0.0.1:8080`, `*:22`) is what's listening.
- `lsof` (list open files):
  - `sudo lsof /path/file` who has that file open; `-t` prints just PIDs.
  - `sudo lsof -i :8080` who uses that port; `lsof -p PID` everything one process has open.
- `fuser -v /path` (psmisc) is a shorter alternative.
- `curl -s http://127.0.0.1:PORT/` fetches a URL quietly.

## Mission
1. Exactly one TCP port **between 20000 and 29999** is listening on this machine. Find it, fetch
   `http://127.0.0.1:<port>/` and save the response body to `~/answer`.
2. Several identical-looking workers are running. Write the **PID** of the process that has
   **`/srv/locks/db.lock`** open into `~/holder` (just the number).
