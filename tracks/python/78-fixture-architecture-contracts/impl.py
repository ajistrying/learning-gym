"""A user repository with two implementations. Read-only: you write tests in exercise.py.

Both classes promise the same contract:
- add(name, email) -> User: email is stored stripped and lowercased; ids are 1, 2, 3, ... in
  insertion order; a second user with the same email (after normalising) raises DuplicateEmail.
- get(user_id) -> User | None.
- find_by_email(email) -> User | None: the query is normalised the same way as on add.
- deactivate(user_id) -> None: the user stays stored but with active=False. Unknown id: KeyError.
- list_active() -> list[User]: active users only, sorted by name.

SqliteUserRepo never commits: the caller owns the transaction (commit or roll back).
Call create_schema(conn) once per connection before using it.
"""
import sqlite3
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str
    active: bool = True


class DuplicateEmail(ValueError):
    pass


def _norm(email: str) -> str:
    return email.strip().lower()


class InMemoryUserRepo:
    def __init__(self):
        self._rows: dict[int, User] = {}

    def add(self, name: str, email: str) -> User:
        email = _norm(email)
        if any(u.email == email for u in self._rows.values()):
            raise DuplicateEmail(email)
        user = User(len(self._rows) + 1, name, email)
        self._rows[user.id] = user
        return user

    def get(self, user_id: int) -> User | None:
        return self._rows.get(user_id)

    def find_by_email(self, email: str) -> User | None:
        email = _norm(email)
        return next((u for u in self._rows.values() if u.email == email), None)

    def deactivate(self, user_id: int) -> None:
        if user_id not in self._rows:
            raise KeyError(user_id)
        self._rows[user_id] = replace(self._rows[user_id], active=False)

    def list_active(self) -> list[User]:
        return sorted((u for u in self._rows.values() if u.active), key=lambda u: u.name)


def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL,"
                 " email TEXT NOT NULL UNIQUE, active INTEGER NOT NULL DEFAULT 1)")
    conn.commit()


class SqliteUserRepo:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def _user(self, row) -> User | None:
        return None if row is None else User(row[0], row[1], row[2], bool(row[3]))

    def add(self, name: str, email: str) -> User:
        email = _norm(email)
        try:
            cur = self._conn.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
        except sqlite3.IntegrityError as e:
            raise DuplicateEmail(email) from e
        return User(cur.lastrowid, name, email)

    def get(self, user_id: int) -> User | None:
        return self._user(self._conn.execute(
            "SELECT id, name, email, active FROM users WHERE id = ?", (user_id,)).fetchone())

    def find_by_email(self, email: str) -> User | None:
        return self._user(self._conn.execute(
            "SELECT id, name, email, active FROM users WHERE email = ?", (_norm(email),)).fetchone())

    def deactivate(self, user_id: int) -> None:
        cur = self._conn.execute("UPDATE users SET active = 0 WHERE id = ?", (user_id,))
        if cur.rowcount == 0:
            raise KeyError(user_id)

    def list_active(self) -> list[User]:
        rows = self._conn.execute("SELECT id, name, email, active FROM users WHERE active = 1 ORDER BY name")
        return [self._user(r) for r in rows]
