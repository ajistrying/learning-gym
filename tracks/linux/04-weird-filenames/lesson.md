# Weird filenames

**Why.** Linux allows almost any byte in a filename: spaces, `*`, newlines, a leading `-`. Scripts
that assume "nice" names break, and sometimes break destructively.

**First principles**
- The **shell** splits your command line into words *before* the program runs. Unquoted spaces split
  words; unquoted `*` `?` `[...]` are expanded to matching names.
- Quotes stop that: `'single'` keeps everything literal, `"double"` still expands `$vars`.
  A backslash escapes one character: `my\ file`.
- A program can't tell whether `-rf` was a filename or an option you typed. Two escapes:
  - `--` means "end of options; everything after is a filename": `rm -- -rf`.
  - Or give a path that doesn't start with `-`: `rm ./-rf`.
- Tab completion quotes names for you. Use it.

**Commands**
- `ls -b` shows escapes for odd characters; `ls -Q` puts names in quotes.
- `cat -- --help`, `mv 'old name' new_name`, `rm -- '*'` (quoted: the literal file named `*`).

## Mission
In `~/weird` (look with `ls -la`, it's a mess):

1. Delete the file literally named `*` and the file named `-rf`. **Every other file must survive.**
2. Rename `my report.txt` to `my_report.txt` (same content).
3. Copy the contents of the file named `--help` into `~/help.txt`.
