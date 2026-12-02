# Count things: sort, uniq, cut

**Why.** "Which customer complains most?", "how many distinct users?" You can answer most of these
in one pipeline, in seconds, without a spreadsheet.

**First principles**
- Unix tools treat text as **records (lines)** made of **fields**. Each tool does one thing and
  passes lines on.
- `cut -d, -f2` splits each line on `,` and keeps field 2 (`-f2,4` or `-f2-` also work).
- `sort` orders lines (text order). `sort -n` numeric, `-r` reverse, `-k2` by the 2nd field,
  `-t,` field separator, `-u` drop duplicates.
- `uniq` drops **adjacent** duplicates; `uniq -c` prefixes each with its count. Always sort first.
- `tail -n +2` skips a header line (prints from line 2).
- `head -n 5` keeps the top 5 after you sort.

**The idiom**
```
cut -d, -f3 data.csv | sort | uniq -c | sort -rn | head
```
reads as: take column 3, group equal values together, count each group, biggest first.

## Mission
`/srv/data/sales.csv` has a header line `date,region,product,amount` and one sale per line.

1. `~/regions.txt`: one line per region in the form `<count> <region>` (leading spaces are fine),
   **most sales first**.
2. `~/products.txt`: every distinct product name, sorted alphabetically, one per line (no header,
   no duplicates).
