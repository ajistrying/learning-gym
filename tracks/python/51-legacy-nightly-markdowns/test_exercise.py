import ast
import inspect
import textwrap
from typing import Protocol

import pytest

import exercise
from exercise import Item


def stock():
    return [
        Item("Apples", "produce", 3, 250), Item("Bananas", "produce", 1, 40),
        Item("Aged Gouda", "cheese", 30, 4900), Item("Brie", "cheese", 1, 1200),
        Item("Baguette", "bakery", 2, 300), Item("Croissant", "bakery", 1, 180),
        Item("Sourdough starter", "bakery", 0, 800),
        Item("Advent calendar", "seasonal", 12, 1500), Item("Easter egg", "seasonal", 3, 400),
        Item("Gift card 25", "giftcard", 0, 2500),
        Item("Pasta", "pantry", 2, 199), Item("Batteries", "hardware", 0, 3),
        Item("Free sample", "pantry", 0, 0),
    ]


def after(nights):
    items = stock()
    for _ in range(nights):
        exercise.update_inventory(items)
    return [(i.name, i.days_left, i.price) for i in items]


# ---- characterization: recorded from the legacy code ----

EXPECTED = {
    1: [("Apples", 2, 225), ("Bananas", 0, 36), ("Aged Gouda", 29, 4949), ("Brie", 0, 1212),
        ("Baguette", 1, 300), ("Croissant", 0, 90), ("Sourdough starter", 0, 800),
        ("Advent calendar", 11, 1500), ("Easter egg", 2, 440), ("Gift card 25", 0, 2500),
        ("Pasta", 1, 199), ("Batteries", -1, 3), ("Free sample", -1, 0)],
    5: [("Apples", -2, 118), ("Bananas", -4, 16), ("Aged Gouda", 25, 5000), ("Brie", -4, 1308),
        ("Baguette", -3, 0), ("Croissant", -4, 0), ("Sourdough starter", 0, 800),
        ("Advent calendar", 7, 1735), ("Easter egg", -2, 33), ("Gift card 25", 0, 2500),
        ("Pasta", -3, 172), ("Batteries", -5, 3), ("Free sample", -5, 0)],
    30: [("Apples", -27, 5), ("Bananas", -29, 5), ("Aged Gouda", 0, 5000), ("Brie", -29, 2118),
         ("Baguette", -28, 0), ("Croissant", -29, 0), ("Sourdough starter", 0, 800),
         ("Advent calendar", -18, 0), ("Easter egg", -27, 0), ("Gift card 25", 0, 2500),
         ("Pasta", -28, 55), ("Batteries", -30, 3), ("Free sample", -30, 0)],
}


@pytest.mark.parametrize("nights", EXPECTED)
def test_stock_after_n_nights_is_unchanged(nights):
    assert after(nights) == EXPECTED[nights]


def test_updates_in_place_and_returns_nothing():
    items = stock()
    assert exercise.update_inventory(items) is None
    assert items[0].days_left == 2


def test_cheese_already_above_the_cap_is_left_alone():
    truffle = Item("Truffle cheddar", "cheese", 5, 6000)  # priced by hand above the cap
    exercise.update_inventory([truffle])
    assert (truffle.days_left, truffle.price) == (4, 6000)


# ---- structure: one rule per category ----

def source(obj):
    return textwrap.dedent(inspect.getsource(obj))


def non_blank_lines(obj):
    return sum(1 for line in source(obj).splitlines() if line.strip())


def test_rule_is_a_protocol():
    assert Protocol in exercise.Rule.__mro__


def test_rules_table():
    assert {"produce", "cheese", "bakery", "seasonal", "giftcard"} <= set(exercise.RULES)
    for category, rule in exercise.RULES.items():
        assert callable(getattr(rule, "update", None)), f"RULES[{category!r}] needs an update(item) method"


def test_rule_for_picks_from_the_table():
    for category in ["produce", "cheese", "bakery", "seasonal", "giftcard"]:
        assert exercise.rule_for(Item("x", category, 5, 100)) is exercise.RULES[category]
    fallback = exercise.rule_for(Item("Toy car", "toys", 0, 100))
    fallback.update(item := Item("Toy car", "toys", 0, 100))
    assert (item.days_left, item.price) == (-1, 95)


def test_update_inventory_only_dispatches():
    tree = ast.parse(source(exercise.update_inventory))
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.If | ast.IfExp | ast.Match)], \
        "update_inventory should not branch: ask rule_for(item) and let the rule decide"
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert not strings, f"no category or product names in update_inventory: {strings}"
    assert non_blank_lines(exercise.update_inventory) <= 6


def test_every_function_and_method_is_short():
    own = [f for _, f in inspect.getmembers(exercise, inspect.isfunction) if f.__module__ == "exercise"]
    for _, cls in inspect.getmembers(exercise, inspect.isclass):
        if cls.__module__ == "exercise":
            own += [f for f in vars(cls).values() if inspect.isfunction(f)
                    and f.__code__.co_filename == exercise.__file__]  # skip dataclass-generated methods
    too_long = {f.__qualname__: n for f in own if (n := non_blank_lines(f)) > 12}
    assert not too_long, f"longer than 12 non-blank lines: {too_long}"


# ---- the new requirement: dairy ----

def test_dairy_loses_value_twice_as_fast_as_produce():
    milk = Item("Milk", "dairy", 2, 200)
    rule = exercise.rule_for(milk)
    assert rule is exercise.RULES["dairy"]
    history = []
    for _ in range(4):
        rule.update(milk)
        history.append((milk.days_left, milk.price))
    assert history == [(1, 160), (0, 128), (-1, 77), (-2, 47)]


def test_dairy_never_below_five_cents():
    yoghurt = Item("Yoghurt", "dairy", 0, 6)
    exercise.update_inventory([yoghurt])
    assert (yoghurt.days_left, yoghurt.price) == (-1, 5)


def test_dairy_in_a_full_run():
    items = stock() + [Item("Butter", "dairy", 1, 300)]
    exercise.update_inventory(items)
    assert [(i.name, i.days_left, i.price) for i in items] == EXPECTED[1] + [("Butter", 0, 240)]
