import pytest

from exercise import checkout, fixed, from_code, no_discount, percentage


def test_strategies_are_functions():
    assert no_discount(1000) == 0
    assert percentage(15)(1000) == 150
    assert fixed(300)(1000) == 300
    assert fixed(300)(100) == 100


def test_percentage_validates_eagerly():
    with pytest.raises(ValueError):
        percentage(101)
    with pytest.raises(ValueError):
        percentage(-1)


def test_checkout_takes_a_callable():
    assert checkout(1000) == 1000
    assert checkout(1000, percentage(10)) == 900
    assert checkout(1000, fixed(2000)) == 0
    assert checkout(1000, lambda s: 1) == 999  # any callable is a strategy
    assert checkout(1000, lambda s: 5000) == 0


def test_from_code():
    assert checkout(2000, from_code("PCT25")) == 1500
    assert checkout(2000, from_code("OFF500")) == 1500
    assert from_code("") is no_discount
    for bad in ["XYZ10", "PCT", "OFFabc", "PCT150"]:
        with pytest.raises(ValueError):
            from_code(bad)
