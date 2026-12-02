# Shell scripts: loops, tests, exit codes

**Why.** Once you've typed the same five commands twice, put them in a script. Scripts are also how
cron, CI and installers talk to the system, and they communicate success through **exit codes**.

**First principles**
- A script is a text file with a **shebang** first line (`#!/bin/bash`) and execute permission
  (`chmod +x`). Run it by path: `~/bin/grade.sh`.
- Variables: `name=value` (no spaces around `=`), read with `"$name"`. **Always quote** expansions.
  `$(cmd)` captures output. `$(( n + 1 ))` does integer arithmetic.
- Loops over files: `for f in /dir/*.txt; do ...; done` (the glob is sorted).
- Tests: `if [ "$n" -ge 50 ]; then ...; else ...; fi`. Numbers: `-eq -ne -lt -le -gt -ge`.
  Strings: `=`, `!=`, `-z` (empty). Files: `-f`, `-d`, `-e`. `[` is a command; the spaces matter.
- `basename /srv/x/alice.txt .txt` prints `alice`; `${f##*/}` strips the directory in pure bash.
- `exit N` ends the script with status N (0-255). Callers check it with `$?`, `if`, `&&` and `||`.
  0 means success, so "number of failures" is a natural exit code.

**Skeleton**
```bash
#!/bin/bash
count=0
for f in /some/dir/*.txt; do
  value=$(cat "$f")
  if [ "$value" -ge 10 ]; then echo "big ${f##*/}"; else count=$((count + 1)); fi
done
exit "$count"
```

## Mission
Write an executable script `~/bin/grade.sh` that, for every file `/srv/scores/*.txt` (each holds one
integer) in glob order, prints `PASS <name>` if the score is **50 or more**, else `FAIL <name>`, where
`<name>` is the filename without directory and without `.txt`.
It must **exit with the number of FAIL lines**. The checker runs it against fresh random scores.
