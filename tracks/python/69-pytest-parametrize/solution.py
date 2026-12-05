import pytest

from impl import ticket_price


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (0, 0), (2, 0),            # free band and its top edge
        (3, 800), (12, 800),       # child band, both edges
        (13, 1400), (64, 1400),    # adult band, both edges
        (65, 900), (120, 900),     # senior band, up to the max age
    ],
)
def test_price_bands_at_their_boundaries(age, expected):
    assert ticket_price(age) == expected


@pytest.mark.parametrize(("age", "expected"), [(13, 1000), (64, 1000)])
def test_students_get_the_adult_discount(age, expected):
    assert ticket_price(age, student=True) == expected


@pytest.mark.parametrize(("age", "expected"), [(1, 0), (10, 800), (65, 900), (90, 900)])
def test_student_flag_does_not_change_other_bands(age, expected):
    assert ticket_price(age, student=True) == expected


@pytest.mark.parametrize("age", [-1, 121, -100])
def test_out_of_range_ages_are_rejected(age):
    with pytest.raises(ValueError, match="age"):
        ticket_price(age)
