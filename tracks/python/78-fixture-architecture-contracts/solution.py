import itertools
import sqlite3

import pytest

from impl import DuplicateEmail, InMemoryUserRepo, SqliteUserRepo, User, create_schema


@pytest.fixture(scope="session")
def conn():
    """Expensive-ish setup done once: connection + schema. Tests never commit, so it stays empty."""
    c = sqlite3.connect(":memory:")
    create_schema(c)
    yield c
    c.close()


@pytest.fixture
def sqlite_repo(conn):
    yield SqliteUserRepo(conn)
    conn.rollback()  # undo this test's writes so the next test starts clean


@pytest.fixture(params=["memory", "sqlite"])
def repo(request):
    if request.param == "memory":
        return InMemoryUserRepo()
    return request.getfixturevalue("sqlite_repo")


@pytest.fixture
def make_user(repo):
    counter = itertools.count(1)

    def make(**overrides) -> User:
        n = next(counter)
        return repo.add(**{"name": f"user{n}", "email": f"user{n}@example.com", **overrides})

    return make


def test_add_returns_the_new_user(repo):
    assert repo.add("Ann", "ann@example.com") == User(1, "Ann", "ann@example.com")


def test_add_normalises_email_and_numbers_ids(repo, make_user):
    first = make_user()
    second = make_user(email="  Bob@Example.COM ")
    assert (first.id, second.id) == (1, 2)
    assert second.email == "bob@example.com"
    assert repo.get(2) == second


def test_get_unknown_id_is_none(repo, make_user):
    make_user()
    assert repo.get(99) is None


def test_find_by_email_normalises_the_query(repo, make_user):
    ann = make_user(name="Ann", email="ann@example.com")
    assert repo.find_by_email(" ANN@example.com") == ann
    assert repo.find_by_email("nobody@example.com") is None


def test_duplicate_email_is_rejected_ignoring_case(repo, make_user):
    make_user(email="ann@example.com")
    with pytest.raises(DuplicateEmail):
        make_user(email="ANN@example.com")


def test_deactivate_keeps_the_user_but_inactive(repo, make_user):
    ann = make_user(name="Ann")
    repo.deactivate(ann.id)
    assert repo.get(ann.id) == User(ann.id, "Ann", ann.email, active=False)
    assert repo.list_active() == []


def test_deactivate_unknown_id_raises(repo):
    with pytest.raises(KeyError):
        repo.deactivate(42)


def test_list_active_is_sorted_by_name(repo, make_user):
    cy, al, bo = make_user(name="Cy"), make_user(name="Al"), make_user(name="Bo")
    repo.deactivate(bo.id)
    assert repo.list_active() == [al, cy]
