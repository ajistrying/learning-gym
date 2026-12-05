from dataclasses import dataclass

ADMIN = "admin"


@dataclass
class _File:
    size: int
    owner: str


@dataclass
class _User:
    capacity: int | None  # None = unlimited
    used: int = 0

    def fits(self, size: int) -> bool:
        return self.capacity is None or self.used + size <= self.capacity

    def remaining(self) -> int | None:
        return None if self.capacity is None else self.capacity - self.used


class CloudStorage:
    def __init__(self) -> None:
        self._files: dict[str, _File] = {}
        self._users: dict[str, _User] = {ADMIN: _User(None)}
        self._backups: dict[str, dict[str, int]] = {}

    # ---- level 1 ----

    def add_file(self, name: str, size: int) -> bool:
        return self._add(ADMIN, name, size)

    def get_file_size(self, name: str) -> int | None:
        file = self._files.get(name)
        return file.size if file else None

    def delete_file(self, name: str) -> int | None:
        file = self._files.pop(name, None)
        if file is None:
            return None
        self._users[file.owner].used -= file.size
        return file.size

    # ---- level 2 ----

    def find_files(self, prefix: str, suffix: str) -> list[str]:
        matches = [(n, f.size) for n, f in self._files.items() if n.startswith(prefix) and n.endswith(suffix)]
        matches.sort(key=lambda m: (-m[1], m[0]))
        return [f"{name}({size})" for name, size in matches]

    # ---- level 3 ----

    def add_user(self, user_id: str, capacity: int) -> bool:
        if user_id in self._users:
            return False
        self._users[user_id] = _User(capacity)
        return True

    def add_file_by(self, user_id: str, name: str, size: int) -> int | None:
        if user_id not in self._users or not self._add(user_id, name, size):
            return None
        return self._users[user_id].remaining()

    # ---- level 4 ----

    def backup_user(self, user_id: str) -> int | None:
        if user_id not in self._users:
            return None
        self._backups[user_id] = {n: f.size for n, f in self._files.items() if f.owner == user_id}
        return len(self._backups[user_id])

    def restore_user(self, user_id: str) -> int | None:
        if user_id not in self._users:
            return None
        for name in [n for n, f in self._files.items() if f.owner == user_id]:
            self.delete_file(name)
        # Files whose names another user took since the backup are skipped (_add refuses them).
        return sum(self._add(user_id, n, size) for n, size in self._backups.get(user_id, {}).items())

    # ---- helpers ----

    def _add(self, user_id: str, name: str, size: int) -> bool:
        user = self._users[user_id]
        if name in self._files or not user.fits(size):
            return False
        self._files[name] = _File(size, user_id)
        user.used += size
        return True
