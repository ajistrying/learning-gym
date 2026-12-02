# Git from the shell: history and branches

**Why.** You'll inspect repos on servers with no GUI: what changed, who changed it, what leaked.
And every change you make should be on a branch, not straight on `main`.

**First principles**
- A commit is a **snapshot** of the whole tree plus a pointer to its parent. History is never
  edited by normal work: deleting a file makes a *new* snapshot without it; old snapshots keep it.
- A **branch** is just a movable name pointing at a commit. `HEAD` is "where you are".

**Reading history**
- `git log --oneline` one line per commit; `--all` include every branch; `--stat` files touched.
- `git log -p` shows each commit's diff (`+` added lines, `-` removed).
  `git log -p -- path` limits that to one path, even a deleted one (the `--` matters then).
- `git show <commit>` one commit's diff; `git show <commit>:path` a file as it was then.
- `git log -S 'text'` finds commits that added or removed that text.

**Making a change on a branch**
- `git switch -c fix-x` creates and switches to a new branch (older: `git checkout -b`).
- Edit, then `git status`, `git diff`, `git add file` (or `git commit -am` for tracked files),
  `git commit -m "message"`.
- `git switch main` goes back; `main` is untouched by commits on your branch.

## Mission
In `~/repo`:

1. Someone committed a file `secrets.env` with an `API_KEY=...` line and deleted it in a later commit.
   Recover the key and write just the value into `~/leaked_key`. (The `API_KEY=changeme` in
   `.env.example` is not it.)
2. Create a branch `fix-readme` from `main`, fix the typo `Welcom` -> `Welcome` in `README.md`, and
   commit it on that branch. Leave `main` unchanged and the working tree clean.
