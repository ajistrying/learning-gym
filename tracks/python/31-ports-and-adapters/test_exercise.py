import inspect
import itertools
import sqlite3
from typing import Protocol

import pytest

from exercise import (ConsoleNotifier, EmailTaken, InMemoryUserRepository, Notifier, SignUp,
                      SqliteUserRepository, User, UserRepository)


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, to: str, message: str) -> None:
        self.sent.append((to, message))


def ids():
    counter = itertools.count(1)
    return lambda: f"u{next(counter)}"


# ---- the use case, tested with in-memory adapters only ----

def test_ports_are_protocols():
    assert Protocol in UserRepository.__mro__ and Protocol in Notifier.__mro__


def test_sign_up_stores_and_notifies():
    users, notifier = InMemoryUserRepository(), FakeNotifier()
    sign_up = SignUp(users, notifier, new_id=ids())
    user = sign_up("  Ada@Example.com ", "Ada")
    assert user == User("u1", "ada@example.com", "Ada")
    assert users.get_by_email("ada@example.com") == user
    assert notifier.sent == [("ada@example.com", "Welcome, Ada!")]


def test_duplicate_email():
    notifier = FakeNotifier()
    sign_up = SignUp(InMemoryUserRepository(), notifier, new_id=ids())
    sign_up("ada@example.com", "Ada")
    with pytest.raises(EmailTaken):
        sign_up("ADA@example.com", "Imposter")
    assert len(notifier.sent) == 1
    assert issubclass(EmailTaken, ValueError)


@pytest.mark.parametrize("email,name", [("no-at-sign", "Ada"), ("a@b.c", "   ")])
def test_invalid_input(email, name):
    notifier = FakeNotifier()
    with pytest.raises(ValueError):
        SignUp(InMemoryUserRepository(), notifier)(email, name)
    assert notifier.sent == []


def test_default_ids_are_unique():
    sign_up = SignUp(InMemoryUserRepository(), FakeNotifier())
    assert sign_up("a@x.io", "A").id != sign_up("b@x.io", "B").id


def test_core_knows_nothing_about_infrastructure():
    src = inspect.getsource(SignUp)
    for word in ("sqlite", "print(", "Sqlite", "InMemory", "Console"):
        assert word not in src, f"SignUp must depend on ports only, found {word!r}"


# ---- adapter contract: every repository passes the same tests ----

@pytest.fixture(params=["memory", "sqlite"])
def repo(request):
    if request.param == "memory":
        yield InMemoryUserRepository()
    else:
        conn = sqlite3.connect(":memory:")
        yield SqliteUserRepository(conn)
        conn.close()


def test_repository_contract(repo):
    assert repo.get_by_email("ada@example.com") is None
    ada = User("u1", "ada@example.com", "Ada")
    repo.add(ada)
    assert repo.get_by_email("ada@example.com") == ada
    assert repo.get_by_email("bob@example.com") is None


def test_use_case_runs_on_sqlite_unchanged(repo):
    user = SignUp(repo, FakeNotifier(), new_id=ids())("ada@example.com", "Ada")
    with pytest.raises(EmailTaken):
        SignUp(repo, FakeNotifier(), new_id=ids())("ada@example.com", "Ada")
    assert repo.get_by_email("ada@example.com") == user


def test_sqlite_data_survives_a_new_adapter_instance():
    conn = sqlite3.connect(":memory:")
    SqliteUserRepository(conn).add(User("u1", "ada@example.com", "Ada"))
    assert SqliteUserRepository(conn).get_by_email("ada@example.com") == User("u1", "ada@example.com", "Ada")
    conn.close()


def test_console_notifier(capsys):
    ConsoleNotifier().send("ada@example.com", "Welcome, Ada!")
    assert capsys.readouterr().out == "to ada@example.com: Welcome, Ada!\n"
