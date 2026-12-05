"""Legacy: the corner shop's nightly price-and-shelf-life update.

Every night after closing, update_inventory(items) runs once over the whole stock. Twelve years of
"just one more special case" live in it. Prices are integer cents; days_left is the number of days
until the best-before date (negative = past it).

The characterization tests pin today's behaviour, quirks included. Restructure it into one rule
object per category (see lesson.md), then add the new "dairy" category.
"""

from dataclasses import dataclass


@dataclass
class Item:  # don't change this class: the till software and the label printer use it too
    name: str
    category: str
    days_left: int
    price: int


def update_inventory(items):
    for item in items:
        if item.category != "giftcard":
            if item.name != "Sourdough starter":
                item.days_left = item.days_left - 1
        if item.category == "produce":
            if item.days_left < 0:
                item.price = item.price - item.price * 20 // 100
            else:
                item.price = item.price - item.price * 10 // 100
            if item.price < 5:
                item.price = 5
        else:
            if item.category == "cheese":
                if item.price < 5000:
                    item.price = item.price + item.price // 100
                    if item.days_left < 0:
                        item.price = item.price + item.price // 100
                    if item.price > 5000:
                        item.price = 5000
            elif item.category == "bakery":
                if item.name != "Sourdough starter":
                    if item.days_left == 0:
                        item.price = item.price // 2
                    else:
                        if item.days_left < 0:
                            item.price = 0
            elif item.category == "seasonal":
                if item.days_left < 0:
                    item.price = item.price // 4
                else:
                    if item.days_left < 10:
                        if item.days_left < 5:
                            item.price = item.price + item.price * 10 // 100
                        else:
                            item.price = item.price + item.price * 5 // 100
            elif item.category == "giftcard":
                pass
            else:
                if item.days_left < 0:
                    if item.price > 0:
                        item.price = item.price - item.price * 5 // 100
                        if item.price < 1:
                            item.price = 1


# TODO (see lesson.md): a Rule protocol, one rule class per category, rule_for(item),
# a tiny update_inventory, then the new DairyRule.
