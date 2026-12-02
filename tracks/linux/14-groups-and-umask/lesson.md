# Groups, shared dirs and umask

**Why.** Two people need to edit the same files. Making them world-writable is sloppy; the right tool
is a **group** plus a directory that keeps new files in that group and group-writable.

**First principles**
- A user has one primary group and any number of supplementary groups: `id alice` shows them.
  Groups live in `/etc/group` (`getent group devs`).
- `groupadd devs` creates a group. `usermod -aG devs alice` **a**ppends alice to it; without `-a`
  you *replace* all her supplementary groups. Changes apply at the next login.
- `chgrp devs dir` (or `chown :devs dir`) changes a file's group.
- The **setgid bit on a directory** (`chmod g+s dir`, or a leading `2` in octal: `2775`) makes new
  files inside inherit the directory's group instead of the creator's primary group.
- `umask` decides the default permissions of new files: it lists bits to **remove**.
  `022` gives 644 files / 755 dirs; `002` keeps group write: 664 / 775, which is what a shared
  directory needs. Set it in `~/.bashrc` so every new interactive shell gets it.
- These are admin actions: use `sudo`.

## Mission
Set up a shared workspace:

1. Create a group `devs` and make both `learner` and `alice` members of it.
2. `/srv/shared` must belong to group `devs` with mode **2775** (group-writable, setgid).
3. Every new interactive shell of `learner` must have umask **0002** (configure it in `~/.bashrc`).
