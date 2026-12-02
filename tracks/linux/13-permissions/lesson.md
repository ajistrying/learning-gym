# Permissions: chmod

**Why.** "Permission denied" is the most common error on a server, and the classic wrong fix is
`chmod 777`. Knowing the model lets you grant exactly what's needed.

**First principles**
- Every file has an **owner**, a **group**, and three permission triplets: for the **u**ser (owner),
  the **g**roup, and **o**thers. Each triplet is `r` read, `w` write, `x` execute.
- `ls -l` shows them: `-rwxr-x---` = owner rwx, group r-x, others nothing. First char: `-` file,
  `d` directory, `l` symlink.
- Octal: r=4, w=2, x=1, summed per triplet. `750` = rwx r-x ---. `644` = rw- r-- r--.
- On **directories** the bits mean something different: `r` list names, `w` create/delete/rename
  entries, `x` enter it / reach things inside. A directory almost always wants `x` wherever it has `r`.
- `chmod 640 f` sets all bits at once. Symbolic mode *adjusts* bits: `chmod u+x f`, `chmod go-w f`,
  `chmod a-x f`, `chmod -R` recurses (careful: same mode for files and dirs).
- `stat -c '%a %n' *` prints octal modes, handy for checking your work.

## Mission
Fix `~/project` so that exactly these modes hold:

| path | mode | meaning |
|---|---|---|
| `deploy.sh` | 750 | owner runs/edits, group can run, others nothing |
| `config.yml` | 640 | owner edits, group reads |
| `secrets/` | 700 | only owner can enter |
| `secrets/key.pem` | 600 | only owner reads/writes |
| `public/` | 755 | everyone can enter and list |
| `public/index.html` | 644 | everyone can read |
| `notes.txt` | remove execute for everyone and write for group and others; keep the rest of its current bits |
