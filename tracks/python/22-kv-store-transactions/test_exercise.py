import pytest

from exercise import KVStore, NoTransactionError


def test_basic_operations():
    db = KVStore()
    assert db.get("a") is None
    db.set("a", "10")
    assert db.get("a") == "10"
    db.set("a", "20")
    assert db.get("a") == "20"
    db.delete("a")
    assert db.get("a") is None
    db.delete("a")                     # deleting a missing key is a no-op
    db.delete("never-existed")


def test_count_tracks_overwrites_and_deletes():
    db = KVStore()
    assert db.count("10") == 0
    db.set("a", "10")
    db.set("b", "10")
    db.set("c", "20")
    assert (db.count("10"), db.count("20")) == (2, 1)
    db.set("a", "20")                  # overwrite moves a from 10 to 20
    assert (db.count("10"), db.count("20")) == (1, 2)
    db.set("a", "20")                  # same value again: no double counting
    assert db.count("20") == 2
    db.delete("b")
    assert db.count("10") == 0


def test_rollback_restores_previous_values_and_absence():
    db = KVStore()
    db.set("a", "1")
    db.begin()
    db.set("a", "2")
    db.set("b", "x")
    db.set("b", "y")
    assert (db.get("a"), db.get("b")) == ("2", "y")
    db.rollback()
    assert (db.get("a"), db.get("b")) == ("1", None)
    assert (db.count("1"), db.count("2"), db.count("y")) == (1, 0, 0)


def test_rollback_restores_a_deleted_key():
    db = KVStore()
    db.set("a", "1")
    db.begin()
    db.delete("a")
    assert db.get("a") is None and db.count("1") == 0
    db.rollback()
    assert db.get("a") == "1" and db.count("1") == 1


def test_nested_rollback_undoes_only_innermost():
    db = KVStore()
    db.begin()
    db.set("a", "10")
    db.begin()
    db.set("a", "20")
    db.begin()
    db.delete("a")
    db.rollback()
    assert db.get("a") == "20"
    db.rollback()
    assert db.get("a") == "10" and db.count("10") == 1 and db.count("20") == 0
    db.rollback()
    assert db.get("a") is None and db.count("10") == 0
    with pytest.raises(NoTransactionError):
        db.rollback()


def test_commit_applies_and_closes_all_transactions():
    db = KVStore()
    db.begin()
    db.set("a", "10")
    db.begin()
    db.set("b", "20")
    db.commit()
    assert (db.get("a"), db.get("b")) == ("10", "20")
    with pytest.raises(NoTransactionError):
        db.rollback()
    with pytest.raises(NoTransactionError):
        db.commit()
    assert (db.get("a"), db.get("b")) == ("10", "20")


def test_new_transaction_after_commit_is_independent():
    db = KVStore()
    db.begin()
    db.set("a", "1")
    db.commit()
    db.begin()
    db.set("a", "2")
    db.rollback()
    assert db.get("a") == "1"


def test_errors_without_transaction():
    db = KVStore()
    with pytest.raises(NoTransactionError):
        db.rollback()
    with pytest.raises(NoTransactionError):
        db.commit()
    assert issubclass(NoTransactionError, RuntimeError)
