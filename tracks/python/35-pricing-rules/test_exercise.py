from decimal import Decimal

import pytest

from domain import Money, Order
from exercise import (Discount, PricingEngine, Quote, best_of, bulk_discount, buy_n_get_one_free,
                      coupon, percent_off)


def eur(text: str) -> Money:
    return Money(Decimal(text))


def order(*lines: tuple[str, str, int]) -> Order:
    o = Order("o1", "c1")
    for sku, price, qty in lines:
        o.add_line(sku, eur(price), qty)
    return o


BASKET = order(("book", "12.50", 2), ("pen", "1.20", 10))  # subtotal 25.00 + 12.00 = 37.00


# ---- individual rules: plain callables Order -> Discount | None ----

def test_percent_off():
    assert percent_off(10)(BASKET) == Discount("10% off", eur("3.70"))
    assert percent_off(Decimal("12.5"), "spring sale")(BASKET) == Discount("spring sale", eur("4.63"))
    assert percent_off(10)(order()) is None
    for bad in [0, -5, 101]:
        with pytest.raises(ValueError):
            percent_off(bad)  # fails when the rule is configured, not when it runs


def test_bulk_discount():
    assert bulk_discount("pen", 10, 20)(BASKET) == Discount("bulk PEN", eur("2.40"))
    assert bulk_discount(" Pen ", 11, 20)(BASKET) is None
    assert bulk_discount("mug", 1, 20)(BASKET) is None
    with pytest.raises(ValueError):
        bulk_discount("pen", 10, 0)


def test_buy_n_get_one_free():
    rule = buy_n_get_one_free("pen", 2)  # every 3rd pen is free
    assert rule(BASKET) == Discount("buy 2 get 1 free PEN", eur("3.60"))  # 10 // 3 = 3 free
    assert rule(order(("pen", "1.20", 2))) is None
    assert buy_n_get_one_free("book", 1)(BASKET) == Discount("buy 1 get 1 free BOOK", eur("12.50"))
    with pytest.raises(ValueError):
        buy_n_get_one_free("pen", 0)


def test_coupon():
    welcome = coupon("WELCOME5", eur("5"), min_subtotal=eur("20"))
    assert welcome(BASKET) == Discount("WELCOME5", eur("5"))
    assert welcome(order(("pen", "1.20", 1))) is None
    assert coupon("X", eur("5"), eur("0"))(order()) is None  # nothing to discount


def test_best_of_picks_the_biggest_single_discount():
    rule = best_of(percent_off(5), coupon("WELCOME5", eur("5"), eur("20")), bulk_discount("mug", 1, 50))
    assert rule(BASKET) == Discount("WELCOME5", eur("5"))  # 5.00 beats 1.85; mug rule doesn't apply
    assert best_of(bulk_discount("mug", 1, 50))(BASKET) is None
    tie = best_of(coupon("A", eur("1"), eur("0")), coupon("B", eur("1"), eur("0")))
    assert tie(BASKET).label == "A"


# ---- the engine ----

def test_quote_totals():
    q = Quote(eur("37.00"), (Discount("a", eur("3.70")), Discount("b", eur("2.40"))))
    assert q.total_discount == eur("6.10") and q.total == eur("30.90")
    assert Quote(eur("10")).total == eur("10")
    assert Quote(eur("4"), (Discount("big", eur("5")),)).total == Money.zero()  # never negative


def test_engine_applies_every_rule_to_the_original_order():
    engine = PricingEngine([percent_off(10), bulk_discount("pen", 10, 20), bulk_discount("mug", 1, 50)])
    q = engine.quote(BASKET)
    assert q == Quote(eur("37.00"), (Discount("10% off", eur("3.70")), Discount("bulk PEN", eur("2.40"))))
    assert q.total == eur("30.90")
    assert PricingEngine().quote(BASKET).total == eur("37.00")


def test_engine_drops_zero_discounts():
    zero = lambda o: Discount("nothing", Money.zero())  # noqa: E731
    assert PricingEngine([zero]).quote(BASKET).discounts == ()


def test_open_closed_new_rule_without_touching_the_engine():
    # A brand-new promotion written by "another team": just a function with the right shape.
    def free_pen_over_30(o: Order) -> Discount | None:
        pen = o.line_for("PEN")
        return Discount("free pen", pen.unit_price) if pen and o.subtotal > eur("30") else None

    engine = PricingEngine([free_pen_over_30, best_of(percent_off(5), percent_off(8))])
    q = engine.quote(BASKET)
    assert [d.label for d in q.discounts] == ["free pen", "8% off"]
    assert q.total == eur("37.00") - eur("1.20") - eur("2.96")


def test_engine_rules_are_fixed_at_construction():
    rules = [percent_off(10)]
    engine = PricingEngine(rules)
    rules.append(percent_off(50))
    assert engine.quote(BASKET).total == eur("33.30")
