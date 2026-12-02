from types import SimpleNamespace

import pytest

from exercise import Timer, Transaction, temp_attr


def fake_clock(*ticks):
    it = iter(ticks)
    return lambda: next(it)


def test_timer_uses_injected_clock():
    t = Timer(clock=fake_clock(10.0, 12.5))
    assert t.elapsed is None
    with t as same:
        assert same is t
    assert t.elapsed == 2.5


def test_timer_does_not_swallow():
    t = Timer(clock=fake_clock(1.0, 4.0))
    with pytest.raises(KeyError):
        with t:
            raise KeyError("x")
    assert t.elapsed == 3.0


def test_temp_attr_restores():
    o = SimpleNamespace(level="info")
    with temp_attr(o, "level", "debug"):
        assert o.level == "debug"
    assert o.level == "info"
    with pytest.raises(RuntimeError):
        with temp_attr(o, "level", "debug"):
            raise RuntimeError
    assert o.level == "info"


def test_temp_attr_deletes_new_attribute():
    o = SimpleNamespace()
    with pytest.raises(ValueError):
        with temp_attr(o, "flag", True):
            assert o.flag is True
            raise ValueError
    assert not hasattr(o, "flag")


def test_transaction_commits():
    store = {"a": 1, "b": 2}
    with Transaction(store) as tx:
        tx["a"] = 10
        del tx["b"]
        assert store == {"a": 1, "b": 2}
    assert store == {"a": 10}


def test_transaction_rolls_back():
    store = {"a": 1}
    with pytest.raises(ZeroDivisionError):
        with Transaction(store) as tx:
            tx["a"] = 99
            1 / 0
    assert store == {"a": 1}
