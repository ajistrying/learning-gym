# Hard links and symlinks

**Why.** Deploy tools switch releases with a symlink (`current -> releases/1.4.2`), atomically and
reversibly. Backup tools use hard links to keep many snapshots without copying data.

**First principles**
- A file's data and metadata live in an **inode** (a number). A directory entry is just a
  *name -> inode* mapping. `ls -i` shows inode numbers; `stat f` shows the link count.
- **Hard link** (`ln target name`): a second name for the same inode. Indistinguishable from the
  original, same content forever, data freed only when the last name goes. Same filesystem only,
  and not for directories.
- **Symbolic link** (`ln -s target name`): a tiny file that contains a *path*. Can point to
  directories, across filesystems, or to nothing at all (dangling). `ls -l` shows `name -> target`.
- Relative symlink targets are resolved relative to the **link's** directory, not your cwd.
  Absolute targets are simplest when in doubt.
- `readlink name` prints the stored path; `readlink -f name` resolves it fully.
- Replace an existing symlink in one step: `ln -sfn newtarget name` (`-n` stops ln from descending
  into the old target directory).
- Versions don't sort as text: `1.10.0` < `1.9.0` alphabetically. `sort -V` sorts versions.

## Mission
1. `~/releases/` contains several version directories. Make `~/current` a **symlink** to the
   **newest** version directory (by version number, not alphabetically or by date).
2. Make `~/backup/data.db` a **hard link** to `~/data.db` (same inode, not a copy).
