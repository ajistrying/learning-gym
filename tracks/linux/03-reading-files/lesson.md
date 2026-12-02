# Line by line

**Why.** Logs are big. You rarely want the whole file: you want the start, the end, one line, or a
count. Opening a multi-GB file in an editor is how laptops freeze.

**First principles**
- Text files are just bytes with `\n` separating lines. Tools that "count lines" count `\n`s.
- Most tools read a file argument **or** stdin, so they chain with pipes: `head -n 50 f | tail -n 5`.

**Commands**
- `less file`: scroll a file of any size. `/word` searches, `n` next hit, `G` end, `g` start, `q` quit.
- `head -n 20 file` first 20 lines; `tail -n 20 file` last 20; `tail -n +5 file` *from* line 5 on;
  `tail -f file` follows a growing log.
- `wc -l file` counts lines (and prints the name); `wc -l < file` prints just the number.
- `sed -n '42p' file` prints only line 42 (`-n` = don't print every line, `p` = print this one).
- `nl file` / `cat -n file` number the lines so you can see where you are.

## Mission
`/srv/logs/server.log` has several thousand lines, and every line looks alike (each ends with a
random `checksum=`), so grepping won't help. Its **first line** tells you which line number you need.

1. Write that **entire line** (exactly as it appears, one line) into `~/line`.
2. Write the **total number of lines** in the file (just the number) into `~/count`.
