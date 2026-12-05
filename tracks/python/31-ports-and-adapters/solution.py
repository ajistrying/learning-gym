"""Sign-up as ports and adapters. In a real project: core.py and adapters.py, and the core never
imports the adapters module."""
import sqlite3
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

# ---------- core: domain + ports + use case ----------


@dataclass(frozen=True)
class User:
    id: str
    email: str
    name: str


class EmailTaken(ValueError):
    pass


class UserRepository(Protocol):
    def get_by_email(self, email: str) -> User | None: ...
    def add(self, user: User) -> None: ...


class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...


class SignUp:
    def __init__(self, users: UserRepository, notifier: Notifier,
                 new_id: Callable[[], str] = lambda: uuid.uuid4().hex) -> None:
        self.users = users
        self.notifier = notifier
        self.new_id = new_id

    def __call__(self, email: str, name: str) -> User:
        email = email.strip().lower()
        if "@" not in email or not name.strip():
            raise ValueError("invalid sign-up")
        if self.users.get_by_email(email) is not None:
            raise EmailTaken(email)
        user = User(self.new_id(), email, name)
        self.users.add(user)
        self.notifier.send(email, f"Welcome, {name}!")
        return user


# ---------- adapters: the outside world, plugged into the ports ----------


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._by_email: dict[str, User] = {}

    def get_by_email(self, email: str) -> User | None:
        return self._by_email.get(email)

    def add(self, user: User) -> None:
        self._by_email[user.email] = user


class SqliteUserRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        conn.execute("create table if not exists users (id text primary key, email text unique, name text)")

    def get_by_email(self, email: str) -> User | None:
        row = self.conn.execute("select id, email, name from users where email = ?", (email,)).fetchone()
        return User(*row) if row else None

    def add(self, user: User) -> None:
        with self.conn:  # commits on success, rolls back on error
            self.conn.execute("insert into users values (?, ?, ?)", (user.id, user.email, user.name))


class ConsoleNotifier:
    def send(self, to: str, message: str) -> None:
        print(f"to {to}: {message}")
