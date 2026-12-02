import json

import pytest

from exercise import (AccountNotFound, Bank, BankError, ConfigError, InsufficientFunds,
                      load_config)


def test_hierarchy():
    assert issubclass(InsufficientFunds, BankError)
    assert issubclass(AccountNotFound, BankError)
    assert not issubclass(AccountNotFound, KeyError)


def test_balance_unknown_account():
    with pytest.raises(AccountNotFound) as e:
        Bank({}).balance("nope")
    assert e.value.account_id == "nope"


def test_withdraw():
    b = Bank({"a": 100})
    b.withdraw("a", 30)
    assert b.balance("a") == 70
    with pytest.raises(InsufficientFunds) as e:
        b.withdraw("a", 500)
    assert (e.value.needed, e.value.available) == (500, 70)
    with pytest.raises(ValueError):
        b.withdraw("a", 0)
    with pytest.raises(AccountNotFound):
        b.withdraw("zz", 1)
    assert b.balance("a") == 70


def test_transfer_is_atomic():
    b = Bank({"a": 100, "b": 0})
    b.transfer("a", "b", 40)
    assert b.accounts == {"a": 60, "b": 40}
    for args in [("a", "missing", 10), ("missing", "b", 10), ("a", "b", 1000), ("a", "b", -5)]:
        with pytest.raises((BankError, ValueError)):
            b.transfer(*args)
        assert b.accounts == {"a": 60, "b": 40}


def test_load_config_chains_cause():
    assert load_config('{"name": "x"}') == {"name": "x"}
    with pytest.raises(ConfigError) as e:
        load_config("{not json")
    assert isinstance(e.value.__cause__, json.JSONDecodeError)


def test_load_config_shape():
    for text in ["[1, 2]", '{"other": 1}']:
        with pytest.raises(ConfigError):
            load_config(text)
