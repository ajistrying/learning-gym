# Columns and sums with awk

**Why.** `cut` grabs columns, but the moment you need "sum column 5 per user" or "rows where CPU
> 50" you want a tiny programming language built for line-oriented text. That's awk.

**First principles**
- awk runs `pattern { action }` on every input line. Missing pattern = every line; missing action =
  print the line.
- Each line is split into fields on whitespace: `$1`, `$2`, ... `$NF` is the last field, `$0` the
  whole line. `-F,` changes the separator.
- Built-ins: `NR` line number, `NF` number of fields. `NR > 1` skips a header.
- Variables need no declaration and start as 0 / "". **Associative arrays** group things:
  `sum[$1] += $5` adds column 5 into a bucket named by column 1.
- `END { ... }` runs after the last line: the place to print totals.
  `for (k in sum) print k, sum[k]` (order is arbitrary, so pipe into `sort`).
- Comparisons are numeric when both sides look like numbers: `$3 > 50`.

**Example**
```
awk -F, 'NR>1 { total[$2] += $4 } END { for (r in total) print r, total[r] }' sales.csv | sort -k2,2nr
```

## Mission
`/srv/data/ps.txt` is a snapshot with the header `USER PID %CPU %MEM RSS COMMAND`.

1. `~/rss_by_user`: for each user, the **sum of the RSS column**, as `user total` (one space),
   **largest total first**.
2. `~/hot`: the COMMAND of every process whose **%CPU is strictly greater than 50**, one per line,
   in the order they appear in the file.
