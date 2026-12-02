import math
from typing import Protocol

import pytest

from exercise import Circle, Closeable, Square, SupportsArea, close_all, largest, total_area


def test_supports_area_is_a_protocol():
    assert Protocol in SupportsArea.__mro__ and SupportsArea._is_protocol


def test_shapes_do_not_inherit():
    for cls in (Circle, Square):
        assert cls.__mro__ == (cls, object), f"{cls.__name__} should not inherit from anything"


def test_total_and_largest():
    shapes = [Circle(1), Square(2)]
    assert total_area(shapes) == pytest.approx(math.pi + 4)
    assert largest(shapes) == Square(2)
    assert largest([]) is None


def test_any_object_with_area_works():
    class Triangle:  # written by someone who never heard of SupportsArea
        def area(self):
            return 6.0
    assert total_area([Triangle(), Square(1)]) == 7.0


def test_close_all():
    class File:
        closed = False

        def close(self):
            self.closed = True

    f1, f2 = File(), File()
    assert isinstance(f1, Closeable) and not isinstance("text", Closeable)
    assert close_all([f1, "text", 3, f2]) == 2
    assert f1.closed and f2.closed
