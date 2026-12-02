# Special bits: setuid and sticky

**Why.** Three extra permission bits change how programs and shared directories behave. Attackers
look for setuid binaries first; admins need to audit them.

**First principles**
- There's a fourth octal digit in front: **4 = setuid**, **2 = setgid**, **1 = sticky**.
  `chmod 4755 f`, `chmod 2775 d`, `chmod 1777 d` (or `u+s`, `g+s`, `+t`).
- **setuid** on an executable: it runs with the **owner's** identity, not the caller's. `ls -l`
  shows `s` in the owner's x slot (`-rwsr-xr-x`). Capital `S` means set but not executable.
- **setgid** on an executable runs with the file's group (`-rwxr-sr-x`); on a directory, new files
  inherit its group (you used that in the groups lesson).
- **sticky** on a directory (`drwxrwxrwt`, like `/tmp`): anyone with write access may create files,
  but only a file's owner can delete or rename it.

**Finding them**
- `find /dir -perm -4000` = "at least the setuid bit set" (the `-` means *all of these bits*, others
  don't matter). `-perm -2000` setgid. `-perm /6000` = *either* bit.
- `find / -perm -4000 -type f 2>/dev/null` is a standard first step in a security audit.

## Mission
1. Write to `~/suid.txt` the absolute paths of all files under `/opt/tools` (any depth) that have the
   **setuid** bit, sorted, one per line. Setgid-only files don't count.
2. `/srv/dropbox` must let everyone create files but stop users deleting each other's files:
   give it mode **1777**.
