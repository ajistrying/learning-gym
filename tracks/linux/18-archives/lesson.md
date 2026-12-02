# Archives: tar, gzip, zip

**Why.** Backups, release artifacts, log bundles and data dumps all arrive as archives, sometimes
nested several deep. You need to unpack them safely and build them correctly.

**First principles**
- **tar** concatenates files (with names, modes, owners) into one stream. **gzip** compresses one
  stream. `.tar.gz`/`.tgz` = both. **zip** bundles and compresses per file.
- `file thing` tells you what something really is, regardless of its extension. Use it at every
  layer of a nested archive.
- tar flags: `c` create, `x` extract, `t` list, `z` gzip, `f FILE` the archive (must be last
  before the name), `v` verbose, `-C dir` work in that directory.
  - `tar -czf out.tar.gz dir` create, `tar -tzf out.tar.gz` list, `tar -xzf in.tar.gz -C dest` extract.
  - `--exclude='*.tmp'` skips matching paths when creating.
  - Paths are stored as you give them: `tar -czf x.tgz docs` stores `docs/...`; `cd` first or use
    `-C` to control that.
- `gunzip f.gz` (= `gzip -d`) replaces `f.gz` with `f`; `zcat f.gz` just prints it.
- `unzip -l f.zip` lists, `unzip f.zip -d dir` extracts, `zip -r out.zip dir` creates.
- **List before you extract** archives from elsewhere, and extract into an empty directory.

## Mission
1. `/srv/incoming/delivery.tar.gz` contains archives inside archives. Unpack it (work in a directory
   of your own, e.g. `~/unpack`) until you reach a text line `flag: <value>`.
   Write just the value into `~/flag`.
2. Create `~/docs.tar.gz`, a gzip-compressed tar of your `~/docs` directory whose entries start with
   `docs/`, **excluding every `*.tmp` file**.
