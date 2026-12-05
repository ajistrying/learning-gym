import ast
import inspect

import pytest

import exercise as ex

LONDON = ex.Address("1 Fleet St", "London", "EC4Y 1AA", "GB")
PARIS = ex.Address("5 Rue Cler", "Paris", "75007", "FR")
TOKYO = ex.Address("1-1 Chiyoda", "Tokyo", "100-0001", "JP")


def shipment(address, weight=1200, **order_kw):
    return ex.Shipment(ex.Order("A-1", ex.Customer("Ada Lovelace", address), weight, **order_kw), "royal-mail")


# ---- characterization: zones, labels and customs must not change ----

@pytest.mark.parametrize("address,zone", [(LONDON, "domestic"), (PARIS, "eu"), (TOKYO, "world")])
def test_shipping_zone(address, zone):
    assert ex.shipping_zone(shipment(address)) == zone


def test_label():
    assert ex.label(shipment(PARIS)) == "ADA LOVELACE\n5 Rue Cler\nParis 75007\nFR"


def test_customs():
    assert ex.customs_declaration(shipment(LONDON)) is None
    assert ex.customs_declaration(shipment(TOKYO, 800)) == {
        "order": "A-1", "consignee": "Ada Lovelace", "country": "JP", "grams": 800}


# ---- structure: hide the delegate ----

def _longest_chain(node):
    """Attribute hops in a chain like a.b().c.d, counted through calls."""
    hops = 0
    while isinstance(node, (ast.Attribute, ast.Call)):
        if isinstance(node, ast.Attribute):
            hops += 1
            node = node.value
        else:
            node = node.func
    return hops


def test_no_chain_longer_than_two_hops():
    tree = ast.parse(inspect.getsource(ex))
    long = sorted({ast.unparse(n) for n in ast.walk(tree)
                   if isinstance(n, ast.Attribute) and _longest_chain(n) > 2})
    assert not long, f"message chains (more than 2 hops): {long}"


def test_delegating_methods():
    s = shipment(PARIS)
    assert s.destination() is PARIS and s.order.destination() is PARIS
    assert s.recipient_name() == s.order.recipient_name() == "Ada Lovelace"


# ---- new requirement: gift orders ship to someone else ----

def test_gift_recipient_changes_where_it_goes_not_who_paid():
    grace = ex.Customer("Grace Hopper", TOKYO)
    s = shipment(LONDON, 500, gift_recipient=grace)
    assert ex.shipping_zone(s) == "world"
    assert ex.label(s).startswith("GRACE HOPPER\n1-1 Chiyoda")
    assert ex.customs_declaration(s)["consignee"] == "Grace Hopper"
    assert s.order.customer.name == "Ada Lovelace"


def test_gift_recipient_defaults_to_none():
    assert shipment(LONDON).order.gift_recipient is None
