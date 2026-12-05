import inspect

import pytest

from exercise import Inventory, OutOfStock, diff


def stocked() -> Inventory:
    inv = Inventory()
    inv.receive("bolt", "A1", 100)
    inv.receive("bolt", "B2", 40)
    inv.receive("nut", "A1", 10)
    inv.receive("washer", "C3", 5)
    return inv


def test_receive_ship_and_quantities():
    # passes before the fix too: keep it passing
    inv = stocked()
    inv.ship("bolt", "A1", 30)
    assert inv.quantity("bolt", "A1") == 70
    assert inv.quantity("bolt") == 110
    assert inv.quantity("gear") == 0
    with pytest.raises(OutOfStock):
        inv.ship("nut", "A1", 11)
    assert list(inv)[:2] == [("bolt", "A1", 70), ("bolt", "B2", 40)]


def test_diff_between_plain_dicts():
    # passes before the fix too
    before = {"bolt": {"A1": 100}, "nut": {"A1": 10}}
    after = {"bolt": {"A1": 70, "B2": 5}}
    assert diff(before, after) == {("bolt", "A1"): -30, ("bolt", "B2"): 5, ("nut", "A1"): -10}


def test_snapshot_is_not_changed_by_later_shipments():
    inv = stocked()
    snap = inv.snapshot()
    inv.ship("bolt", "A1", 25)
    inv.receive("nut", "B2", 3)
    assert snap["bolt"]["A1"] == 100
    assert "B2" not in snap["nut"]
    assert diff(snap, inv.snapshot()) == {("bolt", "A1"): -25, ("nut", "B2"): 3}


def test_restore_can_be_repeated_from_the_same_snapshot():
    inv = stocked()
    snap = inv.snapshot()
    inv.ship("bolt", "A1", 100)
    inv.restore(snap)
    assert inv.quantity("bolt", "A1") == 100
    inv.ship("bolt", "A1", 60)          # activity after the rollback...
    inv.restore(snap)                   # ...must not have leaked into the snapshot
    assert inv.quantity("bolt", "A1") == 100
    assert snap["bolt"]["A1"] == 100


def test_purge_removes_empty_locations_and_skus():
    inv = stocked()
    inv.ship("washer", "C3", 5)        # washer is gone everywhere
    inv.ship("bolt", "B2", 40)         # bolt still has stock at A1
    assert inv.purge_empty() == ["washer"]
    assert inv.skus() == ["bolt", "nut"]
    assert list(inv) == [("bolt", "A1", 100), ("nut", "A1", 10)]


def test_purge_with_several_empty_skus():
    inv = stocked()
    for sku, location, qty in list(inv):
        inv.ship(sku, location, qty)
    assert inv.purge_empty() == ["bolt", "nut", "washer"]
    assert inv.skus() == []
    assert inv.purge_empty() == []


def test_public_api_unchanged():
    assert list(inspect.signature(Inventory.restore).parameters) == ["self", "snapshot"]
    assert list(inspect.signature(Inventory.purge_empty).parameters) == ["self"]
