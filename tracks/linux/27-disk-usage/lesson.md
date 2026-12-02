# Disk full: find the space hog

**Why.** "No space left on device" takes down databases and builds. You need to find *where* the
space went in minutes, and free it without breaking running services.

**First principles**
- `df -h` shows each **filesystem**: size, used, available, mount point. Start here: which disk is full?
- `du` walks a directory and sums the space its files use. `du -sh dir` one total,
  `du -h -d1 dir` (`--max-depth=1`) one line per child, `du -sh dir/*` the same with a glob.
- Sort human sizes with `sort -h` (understands K/M/G); with plain `du -s` (KiB) use `sort -n`.
  So: `du -h -d1 /srv | sort -h | tail` shows the biggest last.
- Drill down: repeat on the biggest child until you find the culprit.
- Big *files*: `find dir -type f -size +5M -exec ls -lh {} +`, or
  `find dir -type f -printf '%s %p\n' | sort -n | tail -1`.
- Many small files can matter too, but bytes are what fill disks: count bytes, not files.
- **Free space safely**: a log may be open by a running process. `rm` frees nothing until it closes.
  `truncate -s 0 file` (or `: > file`) empties it in place and frees the space immediately.

## Mission
`/srv/storage/projects/` has several project directories.

1. Write the absolute path of the project directory (a direct child of `/srv/storage/projects`)
   that uses the **most disk space** into `~/hog` (e.g. `/srv/storage/projects/foo`).
2. Inside that project, find the **single largest file** and **empty it to 0 bytes without deleting
   it**. Don't touch anything else.
