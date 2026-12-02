from collections.abc import Callable

Discount = Callable[[int], int]


def no_discount(subtotal: int) -> int:
    return 0


def percentage(pct: int) -> Discount:
    if not 0 <= pct <= 100:
        raise ValueError(f"percentage must be 0..100, got {pct}")
    return lambda subtotal: subtotal * pct // 100


def fixed(amount: int) -> Discount:
    return lambda subtotal: min(amount, subtotal)


def checkout(subtotal: int, discount: Discount = no_discount) -> int:
    return max(subtotal - discount(subtotal), 0)


FACTORIES: dict[str, Callable[[int], Discount]] = {"PCT": percentage, "OFF": fixed}


def from_code(code: str) -> Discount:
    if not code:
        return no_discount
    prefix, number = code[:3], code[3:]
    if prefix not in FACTORIES or not number.isdigit():
        raise ValueError(f"unknown coupon code: {code!r}")
    return FACTORIES[prefix](int(number))
