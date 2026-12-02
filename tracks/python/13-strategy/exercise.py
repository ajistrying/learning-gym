from collections.abc import Callable


def checkout(subtotal, kind="none", value=0):
    # Every new discount type means editing this function again.
    if kind == "none":
        discount = 0
    elif kind == "percentage":
        discount = subtotal * value // 100
    elif kind == "fixed":
        discount = min(value, subtotal)
    else:
        raise ValueError(kind)
    return max(subtotal - discount, 0)


# TODO: Discount, no_discount, percentage, fixed, from_code; new checkout (see lesson.md)
