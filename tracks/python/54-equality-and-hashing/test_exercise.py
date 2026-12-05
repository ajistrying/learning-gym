import dataclasses

import pytest

from exercise import Customer, EmailAddress, GeoPoint, mailing_list, unique_customers


# ---- EmailAddress: a hand-written value object ----

def test_email_is_normalised_and_equal_by_value():
    a, b = EmailAddress("  Ada@Example.COM "), EmailAddress("ada@example.com")
    assert a.value == "ada@example.com"
    assert a == b and not (a != b)
    assert a is not b  # equal, but two different objects
    assert EmailAddress("bob@example.com") != a


def test_email_rejects_garbage():
    for bad in ["", "ada", "@example.com", "ada@", "a@b@c"]:
        with pytest.raises(ValueError):
            EmailAddress(bad)


def test_email_is_not_equal_to_a_plain_string():
    a = EmailAddress("ada@example.com")
    assert a != "ada@example.com"
    assert a.__eq__("ada@example.com") is NotImplemented  # let Python try the other side


def test_equal_emails_hash_equal_and_work_as_keys():
    a, b = EmailAddress("ADA@example.com"), EmailAddress("ada@example.com")
    assert hash(a) == hash(b)
    assert len({a, b}) == 1
    assert {a: "first"}[b] == "first"


def test_email_is_read_only():
    a = EmailAddress("ada@example.com")
    with pytest.raises(AttributeError):
        a.value = "eve@example.com"


def test_email_repr():
    assert repr(EmailAddress("Ada@Example.com")) == "EmailAddress('ada@example.com')"


# ---- GeoPoint: a dataclass value object ----

def test_geopoint_is_frozen_and_hashable():
    p = GeoPoint(52.52, 13.405)
    assert p == GeoPoint(52.52, 13.405)
    assert {p: "Berlin"}[GeoPoint(52.52, 13.405)] == "Berlin"
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.lat = 0.0


# ---- Customer: an entity, equal by identity (its id) ----

def ada():
    return Customer(1, "Ada", EmailAddress("ada@example.com"))


def test_customer_equality_is_by_id_only():
    renamed = Customer(1, "Ada Lovelace", EmailAddress("ada@lovelace.org"))
    assert ada() == renamed
    assert Customer(2, "Ada", EmailAddress("ada@example.com")) != ada()
    assert ada() != 1


def test_customer_hash_survives_mutation():
    c = ada()
    seen = {c}
    c.name = "Countess of Lovelace"  # entities change over time...
    assert c in seen                 # ...but stay findable, because the hash only uses the id
    assert hash(c) == hash(Customer(1, "anything", EmailAddress("x@y.z")))


def test_unique_customers_keeps_first_occurrence_in_order():
    first = ada()
    later_copy = Customer(1, "Ada (dup)", EmailAddress("ada@example.com"))
    grace = Customer(2, "Grace", EmailAddress("grace@example.com"))
    result = unique_customers([first, grace, later_copy, grace])
    assert result == [first, grace]
    assert result[0] is first


def test_mailing_list_dedupes_by_address_value():
    customers = [ada(), Customer(2, "Ada again", EmailAddress("ADA@example.com")),
                 Customer(3, "Grace", EmailAddress("grace@example.com"))]
    assert mailing_list(customers) == {EmailAddress("ada@example.com"), EmailAddress("grace@example.com")}
