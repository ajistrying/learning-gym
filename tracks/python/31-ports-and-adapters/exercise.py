"""Legacy sign-up: business rules welded to SQLite, uuid and print.

To test "emails are unique" you need a database. To send real emails you must edit the rules.
Restructure it as ports and adapters: see lesson.md. (You may delete sign_up when done.)
"""
import sqlite3
import uuid


def sign_up(conn: sqlite3.Connection, email: str, name: str) -> str:
    email = email.strip().lower()
    if "@" not in email or not name.strip():
        raise ValueError("invalid sign-up")
    conn.execute("create table if not exists users (id text primary key, email text unique, name text)")
    if conn.execute("select 1 from users where email = ?", (email,)).fetchone():
        raise ValueError("email taken")
    user_id = uuid.uuid4().hex
    conn.execute("insert into users values (?, ?, ?)", (user_id, email, name))
    conn.commit()
    print(f"to {email}: Welcome, {name}!")
    return user_id


# TODO
# core:     User, EmailTaken, ports UserRepository + Notifier, use case SignUp
# adapters: InMemoryUserRepository, SqliteUserRepository, ConsoleNotifier
