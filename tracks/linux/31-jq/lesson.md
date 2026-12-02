# JSON on the command line: jq

**Why.** APIs, cloud CLIs, Kubernetes and package managers all speak JSON. `grep` and `cut` can't
parse it reliably; `jq` can, and it composes with pipes like every other Unix tool.

**First principles**
- jq runs a **filter** over JSON input. `.` is the whole input; `jq . file` pretty-prints it.
- `.name` a field, `.[0]` an element, `.[]` explode an array into a stream of its elements.
- Filters chain with `|`, like the shell: `.[] | .email`.
- `select(cond)` keeps only items where `cond` is true:
  `.[] | select(.active and .role == "admin")`.
- `-r` raw output: strings without quotes, one per line, ready for `sort`, `wc`, files.
- Building output: `{name, email}` makes objects, `[ ... ]` collects a stream into an array,
  `length` counts, `map(f)` applies f to each element.
- Grouping: `group_by(.country)` sorts and splits an array into arrays of equal country;
  `map({key: .[0].country, value: length}) | from_entries` turns that into one object.
- Explore step by step: `jq '.[0]' file`, `jq '.[0] | keys' file`, then build the real filter.

## Mission
`/srv/api/users.json` is an array of user objects.

1. `~/admins.txt`: the `email` of every user who is **active** and has role **`admin`**,
   sorted alphabetically, one per line, **no quotes**.
2. `~/by_country.json`: a JSON object mapping each country code to its number of users, e.g.
   `{"BR": 7, "DE": 3}` (key order and formatting don't matter).
