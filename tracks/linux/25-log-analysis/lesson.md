# Capstone: access log forensics

**Why.** The site is slow and someone asks "who is hammering us?" You have one access log and a
shell. This is the bread-and-butter of on-call work, and it's all pipelines you already know.

**First principles**
- Combined log format, one request per line:
  ```
  203.0.113.7 - - [10/Jun/2024:13:55:36 +0000] "GET /cart HTTP/1.1" 404 512 "-" "curl/8.5.0"
  ```
  Split on spaces: `$1` IP, `$7` path, `$9` status, `$10` bytes.
  The user agent contains spaces, so split on `"` instead: with `awk -F'"'`, `$2` is the request
  line and `$6` is the user agent.
- The counting idiom: `awk '{print $1}' log | sort | uniq -c | sort -rn | head -n 5`.
- Filter rows with an awk condition before extracting: `awk '$9 == 404 {print $7}'`.
- Count matching rows: `awk -F'"' '$6 ~ /curl/' log | wc -l` or `awk '... {n++} END {print n}'`.
- Sanity-check each stage with `| head` before adding the next one.

## Mission
Analyse `/srv/logs/access.log`:

1. `~/top_ips`: the **5** busiest client IPs as `<count> <ip>`, most requests first.
2. `~/not_found`: every distinct **path** that got a **404**, sorted, one per line.
3. `~/curl_count`: the number of requests whose **user agent** contains `curl` (just the number).
   Careful: some *paths* contain "curl" too.
