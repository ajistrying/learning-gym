# Users and sudo rules

**Why.** Services and deploy bots should run as their own users, with exactly the privileges they
need. A CI user that can run *one* command as root is fine; one with `ALL` is a root shell.

**First principles**
- Accounts are lines in `/etc/passwd` (`name:x:uid:gid:comment:home:shell`); `getent passwd deploy`
  shows one. Groups are in `/etc/group`.
- `useradd -m -s /bin/bash -G adm deploy`: `-m` create the home dir, `-s` login shell, `-G`
  supplementary groups. Without `-m`/`-s` you get no home and `/bin/sh`. (`adduser` is Debian's
  friendlier interactive wrapper.) `userdel -r` removes a user and their home.
- `sudo` reads `/etc/sudoers` plus every file in `/etc/sudoers.d/`. A rule reads:
  `who  where=(as_whom)  [NOPASSWD:] commands`, e.g.
  `deploy ALL=(root) NOPASSWD: /usr/bin/systemctl restart web`. Use **full paths**.
- Sudoers files should be owned by root, mode `0440`. Edit with `sudo visudo -f /etc/sudoers.d/name`,
  or write it and then check with `sudo visudo -cf file`.
- `sudo -l -U deploy` lists what a user may run. `sudo -u deploy cmd` runs something as them.
- Writing a root-owned file from a normal shell: `echo '...' | sudo tee /etc/sudoers.d/x`
  (plain `sudo echo ... > file` fails: the redirection happens in *your* unprivileged shell).

## Mission
1. Create user `deploy` with a home directory `/home/deploy` and login shell `/bin/bash`,
   and make it a member of the `adm` group (log readers).
2. Allow `deploy` to run **`/usr/bin/tail`** as root **without a password**, and nothing else as
   root. Put the rule in `/etc/sudoers.d/deploy`; it must pass `visudo -c`.
