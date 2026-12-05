import inspect

import pytest

from exercise import Cart, CartStore, CouponError, LineItem


def test_line_items_and_subtotal_with_explicit_items():
    # passes before the fix too: keep it passing
    cart = Cart("s-explicit", items=[LineItem("pen", 3, 150), LineItem("pad", 1, 400)])
    assert cart.subtotal_cents() == 850
    with pytest.raises(ValueError):
        cart.add("pen", 150, quantity=0)


def test_unknown_coupon_is_rejected():
    # passes before the fix too
    with pytest.raises(CouponError):
        Cart("s-unknown", items=[]).apply_coupon("FREESTUFF")


def test_new_cart_starts_empty_even_after_other_carts_were_used():
    first = Cart("s-1")
    first.add("mug", 1200)
    second = Cart("s-2")
    assert second.items == []
    assert second.subtotal_cents() == 0


def test_sessions_do_not_see_each_others_items():
    store = CartStore()
    alice = store.get_or_create("alice")
    bob = store.get_or_create("bob")
    alice.add("book", 2500)
    alice.add("book", 2500)
    bob.add("pen", 150, quantity=2)
    assert [(i.sku, i.quantity) for i in alice.items] == [("book", 2)]
    assert [(i.sku, i.quantity) for i in bob.items] == [("pen", 2)]
    assert store.checkout("alice") == 5000
    assert store.checkout("bob") == 300


def test_coupons_belong_to_one_cart():
    store = CartStore()
    alice = store.get_or_create("alice-c")
    alice.add("lamp", 10000)
    alice.apply_coupon("WELCOME10")
    assert alice.total_cents() == 9000

    bob = store.get_or_create("bob-c")
    bob.add("lamp", 10000)
    assert bob.total_cents() == 10000            # Alice's coupon must not discount Bob
    bob.apply_coupon("WELCOME10")                # and Bob may still use the code himself
    assert bob.total_cents() == 9000


def test_same_coupon_twice_in_one_cart_is_rejected():
    cart = Cart("s-dup")
    cart.add("chair", 5000)
    cart.apply_coupon("SPRING20")
    with pytest.raises(CouponError):
        cart.apply_coupon("SPRING20")
    assert cart.total_cents() == 4000


def test_checkout_then_new_session_with_same_id_is_fresh():
    store = CartStore()
    store.get_or_create("s-again").add("tea", 800)
    assert store.checkout("s-again") == 800
    assert store.get_or_create("s-again").subtotal_cents() == 0


def test_public_api_unchanged():
    assert list(inspect.signature(Cart.__init__).parameters) == ["self", "session_id", "items"]
    assert list(inspect.signature(Cart.add).parameters) == ["self", "sku", "unit_price_cents", "quantity"]
