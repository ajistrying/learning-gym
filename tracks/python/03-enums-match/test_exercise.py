import math

import pytest

from exercise import Circle, OrderStatus, Rect, area, next_status, parse_command


def test_status_is_str_enum():
    assert OrderStatus("paid") is OrderStatus.PAID
    assert OrderStatus.SHIPPED == "shipped"
    assert [s.value for s in OrderStatus] == ["pending", "paid", "shipped", "cancelled"]


def test_transitions():
    assert next_status(OrderStatus.PENDING, "pay") is OrderStatus.PAID
    assert next_status(OrderStatus.PAID, "ship") is OrderStatus.SHIPPED
    assert next_status(OrderStatus.PENDING, "cancel") is OrderStatus.CANCELLED
    assert next_status(OrderStatus.PAID, "cancel") is OrderStatus.CANCELLED


@pytest.mark.parametrize("status,event", [
    (OrderStatus.SHIPPED, "cancel"), (OrderStatus.PENDING, "ship"),
    (OrderStatus.CANCELLED, "pay"), (OrderStatus.PAID, "fly")])
def test_illegal_transitions(status, event):
    with pytest.raises(ValueError):
        next_status(status, event)


def test_area():
    assert area(Circle(2)) == pytest.approx(math.pi * 4)
    assert area(Rect(3, 4)) == 12
    with pytest.raises(TypeError):
        area("triangle")


def test_parse_command():
    assert parse_command("go north") == ("move", "north")
    assert parse_command("quit") == ("quit",)
    assert parse_command("exit") == ("quit",)
    assert parse_command("take lamp key") == ("take", ["lamp", "key"])
    assert parse_command("take") == ("unknown",)
    assert parse_command("go") == ("unknown",)
    assert parse_command("") == ("unknown",)
