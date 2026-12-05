"""The nightly update, one small rule object per category."""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Item:
    name: str
    category: str
    days_left: int
    price: int


class Rule(Protocol):
    def update(self, item: Item) -> None: ...


def _minus_percent(price: int, pct: int) -> int:
    return price - price * pct // 100


@dataclass(frozen=True)
class Markdown:
    """Loses fresh_pct a night, expired_pct once past best-before, never below floor."""
    fresh_pct: int
    expired_pct: int
    floor: int = 5

    def update(self, item: Item) -> None:
        item.days_left -= 1
        pct = self.expired_pct if item.days_left < 0 else self.fresh_pct
        item.price = max(self.floor, _minus_percent(item.price, pct))


class Ripening:
    """Aged cheese: +1% a night (another +1% past best-before), capped."""
    CAP = 5000

    def update(self, item: Item) -> None:
        item.days_left -= 1
        if item.price >= self.CAP:
            return
        item.price += item.price // 100
        if item.days_left < 0:
            item.price += item.price // 100
        item.price = min(item.price, self.CAP)


class DayOld:
    """Bread: half price on its last day, given away after that."""

    def update(self, item: Item) -> None:
        item.days_left -= 1
        if item.days_left == 0:
            item.price //= 2
        elif item.days_left < 0:
            item.price = 0


class Seasonal:
    """Prices climb as the season closes in, then clearance quarters them every night."""

    def update(self, item: Item) -> None:
        item.days_left -= 1
        if item.days_left < 0:
            item.price //= 4
        elif item.days_left < 5:
            item.price += item.price * 10 // 100
        elif item.days_left < 10:
            item.price += item.price * 5 // 100


class NeverChanges:
    def update(self, item: Item) -> None:
        pass


class ShelfStable:
    """Everything else: 5% off a night once past best-before, never below 1 (free stays free)."""

    def update(self, item: Item) -> None:
        item.days_left -= 1
        if item.days_left < 0 and item.price > 0:
            item.price = max(1, _minus_percent(item.price, 5))


RULES: dict[str, Rule] = {
    "produce": Markdown(10, 20),
    "dairy": Markdown(20, 40),
    "cheese": Ripening(),
    "bakery": DayOld(),
    "seasonal": Seasonal(),
    "giftcard": NeverChanges(),
}
NEVER_CHANGE_BY_NAME = {"Sourdough starter"}  # a living culture: it doesn't age or get marked down
DEFAULT_RULE: Rule = ShelfStable()


def rule_for(item: Item) -> Rule:
    if item.name in NEVER_CHANGE_BY_NAME:
        return NeverChanges()
    return RULES.get(item.category, DEFAULT_RULE)


def update_inventory(items: list[Item]) -> None:
    for item in items:
        rule_for(item).update(item)
