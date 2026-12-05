import pytest

from exercise import (Account, Deposited, InsufficientFunds, LowBalance, MessageBus, UnitOfWork,
                      Withdrawn, transfer)


def recording_bus(*event_types):
    published = []
    bus = MessageBus({t: [published.append] for t in event_types})
    return bus, published


# ---- the aggregate: pure domain logic, no database ----

def test_account_records_events():
    acc = Account("a", 5000)
    acc.deposit(500)
    acc.withdraw(2000)
    assert acc.balance == 3500
    assert acc.events == [Deposited("a", 500), Withdrawn("a", 2000)]


def test_low_balance_event_below_threshold_only():
    acc = Account("a", 3000)
    acc.withdraw(2000)          # 1000 left: not below the threshold
    acc.withdraw(1)             # 999 left
    assert acc.events == [Withdrawn("a", 2000), Withdrawn("a", 1), LowBalance("a", 999)]


def test_insufficient_funds_changes_nothing():
    acc = Account("a", 100)
    with pytest.raises(InsufficientFunds):
        acc.withdraw(101)
    assert acc.balance == 100 and acc.events == []


# ---- message bus ----

def test_bus_dispatches_by_type_in_order():
    calls = []
    bus = MessageBus({Deposited: [lambda e: calls.append(("first", e)), lambda e: calls.append(("second", e))]})
    bus.handle(Deposited("a", 1))
    bus.handle(Withdrawn("a", 1))   # no handlers: ignored
    assert calls == [("first", Deposited("a", 1)), ("second", Deposited("a", 1))]


# ---- unit of work ----

def test_uow_only_persists_on_commit():
    db = {"a": 5000}
    with UnitOfWork(db) as uow:
        uow.accounts.get("a").deposit(100)
    assert db == {"a": 5000}, "leaving the block without commit() must not persist"
    with UnitOfWork(db) as uow:
        uow.accounts.get("a").deposit(100)
        uow.commit()
    assert db == {"a": 5100}


def test_uow_returns_the_same_object_within_a_block():
    with UnitOfWork({"a": 1}) as uow:
        assert uow.accounts.get("a") is uow.accounts.get("a")


def test_collect_new_events_drains():
    with UnitOfWork({"a": 5000}) as uow:
        uow.accounts.get("a").deposit(1)
        uow.commit()
    assert list(uow.collect_new_events()) == [Deposited("a", 1)]
    assert list(uow.collect_new_events()) == []


# ---- the service: transfer ----

def test_transfer_commits_then_publishes():
    db = {"alice": 5000, "bob": 0}
    seen_db_during_handling = []
    published = []

    def handler(event):
        seen_db_during_handling.append(dict(db))
        published.append(event)

    bus = MessageBus({Withdrawn: [handler], Deposited: [handler], LowBalance: [handler]})
    transfer(UnitOfWork(db), bus, "alice", "bob", 4500)
    assert db == {"alice": 500, "bob": 4500}
    assert published == [Withdrawn("alice", 4500), LowBalance("alice", 500), Deposited("bob", 4500)]
    assert all(snapshot == db for snapshot in seen_db_during_handling), "publish only after commit"


def test_failed_transfer_persists_nothing_and_publishes_nothing():
    db = {"alice": 100, "bob": 0}
    bus, published = recording_bus(Withdrawn, Deposited, LowBalance)
    with pytest.raises(InsufficientFunds):
        transfer(UnitOfWork(db), bus, "alice", "bob", 500)
    assert db == {"alice": 100, "bob": 0} and published == []


def test_half_done_transfer_is_rolled_back():
    db = {"alice": 5000}
    bus, published = recording_bus(Withdrawn, Deposited, LowBalance)
    with pytest.raises(KeyError):
        transfer(UnitOfWork(db), bus, "alice", "nobody", 100)   # withdraw ran, deposit failed
    assert db == {"alice": 5000} and published == []


@pytest.mark.parametrize("source,target,amount", [("alice", "bob", 0), ("alice", "bob", -5), ("alice", "alice", 10)])
def test_transfer_validation(source, target, amount):
    db = {"alice": 5000, "bob": 0}
    bus, _ = recording_bus()
    with pytest.raises(ValueError):
        transfer(UnitOfWork(db), bus, source, target, amount)
    assert db == {"alice": 5000, "bob": 0}


def test_uow_is_reusable():
    db = {"alice": 5000, "bob": 0}
    uow = UnitOfWork(db)
    bus, published = recording_bus(Deposited)
    transfer(uow, bus, "alice", "bob", 1000)
    transfer(uow, bus, "bob", "alice", 400)
    assert db == {"alice": 4400, "bob": 600}
    assert published == [Deposited("bob", 1000), Deposited("alice", 400)]
