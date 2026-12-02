import dataclasses
import inspect

import pytest

from exercise import Address, Parcel, ShippingOptions, quote

HOME = Address("Ann", "Main 1", "Delft", "2611AB", "NL")
ABROAD = Address("Bob", "High St 2", "Leeds", "LS1 4AP", "GB")


def test_quote_has_a_short_signature():
    assert len(inspect.signature(quote).parameters) <= 3


@pytest.mark.parametrize("cls", [Address, Parcel, ShippingOptions])
def test_value_objects_are_frozen(cls):
    assert dataclasses.is_dataclass(cls) and cls.__dataclass_params__.frozen


def test_address_validates():
    with pytest.raises(ValueError):
        Address("Ann", "Main 1", "Delft", "2611ab", "NL")
    with pytest.raises(ValueError):
        Address("Ann", "Main 1", "Delft", "", "GB")
    assert ABROAD.postcode == "LS1 4AP"


def test_parcel_validates_and_computes():
    with pytest.raises(ValueError):
        Parcel(0, 10, 10, 10)
    with pytest.raises(ValueError):
        Parcel(1, 10, -1, 10)
    assert Parcel(2.2, 10, 10, 10).billable_kg() == 3
    assert Parcel(1, 50, 40, 30).billable_kg() == 12


def test_pricing_rules_unchanged():
    small = Parcel(2.2, 10, 10, 10)
    assert quote(small, HOME) == 800
    assert quote(small, ABROAD) == 1800
    assert quote(small, HOME, ShippingOptions(express=True)) == 1600
    assert quote(small, ABROAD, ShippingOptions(express=True, insured=True)) == 3850
    assert quote(Parcel(1, 50, 40, 30), HOME) == 1700
