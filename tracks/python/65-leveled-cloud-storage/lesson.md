# Leveled interview: cloud file storage

## The format
A progressive assessment: one spec, 4 levels, ~90 minutes, each level unlocked by passing the
previous one. Build them in order even though you can read ahead. `gym check` stops at the first
failing level (`TestLevel1` .. `TestLevel4`).

## The spec
Implement `CloudStorage()`. File names are full paths (`"/docs/a.txt"`) and unique across the whole
store; sizes are ints `>= 0`. Nothing here depends on time, so there are no timestamps.

### Level 1: files (~10 min)
- `add_file(name, size) -> bool`: `False` if a file with that name already exists (nothing changes).
- `get_file_size(name) -> int | None`: `None` if missing.
- `delete_file(name) -> int | None`: removes it and returns its size; `None` if missing. A deleted
  name can be added again.

### Level 2: search (~15 min)
- `find_files(prefix, suffix) -> list[str]`: files whose name starts with `prefix` **and** ends with
  `suffix` (either may be `""`), formatted `"name(size)"`.
- **Order:** size descending, ties by name ascending (plain string order).

### Level 3: users and capacity (~25 min)
- A built-in user `"admin"` exists from the start with **unlimited** capacity. Files added with
  level-1 `add_file` belong to `"admin"`.
- `add_user(user_id, capacity) -> bool`: `False` if the id exists (including `"admin"`).
- `add_file_by(user_id, name, size) -> int | None`: add a file owned by the user and return the user's
  **remaining** capacity. `None` (nothing changes) if the user is unknown, the name is taken (by
  anyone), or the user's total would exceed `capacity`. Reaching it exactly is fine.
- `delete_file` frees the owner's capacity. `find_files` still searches every user's files.

### Level 4: per-user backup and restore (~25 min)
- `backup_user(user_id) -> int | None`: store a copy of the user's files (name and size), replacing
  that user's previous backup. Returns the number of files backed up; `None` for an unknown user.
- `restore_user(user_id) -> int | None`: delete **all** the user's current files, then re-add the
  files from their latest backup. A backed-up name that now belongs to another user is **skipped**.
  No backup ever taken means "restore to empty". Returns the number of files actually restored;
  `None` for an unknown user. Other users' files are never touched.

## Design for the later levels
- Store a small record per file (`size`, later `owner`) rather than a bare int. Level 3 then adds a
  field instead of a second dict you must keep in sync.
- Treat level 1 as "the admin user with no limit". If `add_file` and `add_file_by` share one private
  `_add(owner, name, size)`, the capacity check, the name check and the bookkeeping live in one place,
  and level 4's restore can reuse it (which gives you "skip names taken by others" for free).
- Keep `used` per user updated on every add and delete instead of summing file sizes on demand. It's
  O(1), but it's an invariant: every path that adds or removes a file must update it.

## How this connects
- **63-leveled-in-memory-db** backed up the whole database by time; here backups are scoped per user.
  Same idea (a copied snapshot), different scope.
- **22-kv-store-transactions**: the `used` counter is a derived index, just like `count(value)` there.
- **18-repository**: the store's public API never exposes its dicts; that's what lets you add owners
  at level 3 without breaking level 1.
- **16-kata-primitive-obsession**: `None` for "unlimited" is a small primitive-obsession smell; a
  `fits(size)` method on the user hides it.
