# Globbing

**Why.** "Move all the 2023 invoices", "delete the .tmp files": the shell can select files by name
pattern without any extra tool. It's fast, but a sloppy pattern hits the wrong files.

**First principles**
- Globs are expanded **by the shell** into a list of matching names, *before* the command runs.
  `mv` never sees `*.jpg`; it sees `a.jpg b.jpg c.jpg`.
- `*` any run of characters (including none), `?` exactly one character,
  `[abc]` one of those, `[0-9]` one digit, `[!0-9]` one non-digit.
- `{a,b}` is **brace expansion**, not a glob: it always generates both words, even if no file matches.
- If nothing matches, bash leaves the pattern as-is (so `mv` complains about a file literally called
  `*.jpg`). `shopt -s nullglob` makes it expand to nothing instead.
- Globs are case-sensitive: `*.jpg` does not match `PHOTO.JPG`. Hidden files are skipped.

**Habit.** Before a destructive command, preview the expansion: `echo mv IMG_01*.jpg dest/` or
`ls -d pattern`. Then press up-arrow and remove the `echo`.

## Mission
`~/photos` has a few hundred files named like `IMG_0137.jpg`, `IMG_0342.JPG`, `IMG_0150.png`,
`IMG_0150.jpeg`, plus some decoys.

Create `~/photos/batch1` and move into it **exactly** the files whose name is `IMG_` + a number from
**0100 to 0199** + extension **`.jpg` or `.JPG`** (nothing else: no `.jpeg`, no `.png`, no `.bak`,
no lowercase `img_`). Everything else stays where it is.
