"""Contract tests for impl.py's user repository: ONE suite, run against BOTH implementations.

Build this fixture architecture (names matter only for `make_user`):
- a session- or module-scoped sqlite3 connection (`:memory:`) with the schema created once;
- a function-scoped SqliteUserRepo that rolls back after each test, so tests stay independent;
- a parametrized `repo` fixture (params=["memory", "sqlite"]) so every test that asks for `repo`
  runs twice;
- a factory fixture `make_user(**overrides)` that adds a user with sensible unique defaults.

Behaviours to cover: what add returns and stores, lookups (by id and by email, hits and misses),
duplicate emails, deactivation (and its error case), and listing active users.

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant. Every
variant breaks only ONE of the two implementations.
"""
import sqlite3

import pytest

from impl import DuplicateEmail, InMemoryUserRepo, SqliteUserRepo, User, create_schema


@pytest.fixture
def repo():
    return InMemoryUserRepo()  # TODO: parametrize over both implementations


def test_add_returns_the_new_user(repo):
    assert repo.add("Ann", "ann@example.com") == User(1, "Ann", "ann@example.com")


# TODO: the connection fixture, the rollback, make_user, and more tests.
