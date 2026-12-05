import dataclasses
import inspect

import pytest

import exercise


def row(room, start, end, day="2026-03-02"):
    return {"room": room, "day": day, "start": start, "end": end}


# ---- characterization: the report must not change ----

def test_report_lists_each_clash_once_in_input_order():
    rows = [row("Ada", "09:00", "10:00"), row("Ada", "09:30", "11:00"), row("Ada", "10:30", "12:00"),
            row("Turing", "09:00", "10:00")]
    assert exercise.conflict_report(rows) == [
        "Ada 2026-03-02 09:00-10:00 clashes with Ada 2026-03-02 09:30-11:00",
        "Ada 2026-03-02 09:30-11:00 clashes with Ada 2026-03-02 10:30-12:00",
    ]


def test_back_to_back_is_not_a_clash():
    assert exercise.conflict_report([row("Ada", "09:00", "10:00"), row("Ada", "10:00", "10:30")]) == []


def test_other_day_or_room_is_not_a_clash():
    rows = [row("Ada", "09:00", "10:00"), row("Ada", "09:00", "10:00", day="2026-03-03"),
            row("Hopper", "09:00", "10:00")]
    assert exercise.conflict_report(rows) == []


def test_nested_booking_is_a_clash():
    assert len(exercise.conflict_report([row("Ada", "08:00", "18:00"), row("Ada", "12:00", "12:15")])) == 1


# ---- structure: the clump becomes a type ----

def test_booking_is_a_frozen_dataclass():
    assert dataclasses.is_dataclass(exercise.Booking)
    assert [f.name for f in dataclasses.fields(exercise.Booking)] == ["room", "day", "start", "end"]
    b = exercise.Booking("Ada", "2026-03-02", 540, 600)
    with pytest.raises(dataclasses.FrozenInstanceError):
        b.start = 0


def test_parse_booking_returns_a_booking():
    assert exercise.parse_booking(row("Ada", "09:05", "10:00")) == exercise.Booking("Ada", "2026-03-02", 545, 600)


def test_booking_behaviour_lives_on_the_booking():
    a = exercise.Booking("Ada", "2026-03-02", 540, 600)
    assert a.overlaps(exercise.Booking("Ada", "2026-03-02", 570, 630)) is True
    assert a.overlaps(exercise.Booking("Ada", "2026-03-02", 600, 630)) is False
    assert a.describe() == "Ada 2026-03-02 09:00-10:00"


def test_no_function_takes_more_than_three_parameters():
    def functions():
        for name, obj in vars(exercise).items():
            if inspect.isfunction(obj) and obj.__module__ == exercise.__name__:
                yield name, obj
            elif inspect.isclass(obj) and obj.__module__ == exercise.__name__:
                yield from ((f"{name}.{m}", f) for m, f in vars(obj).items() if inspect.isfunction(f))
    too_many = {n: len(inspect.signature(f).parameters) for n, f in functions()
                if len(inspect.signature(f).parameters) > 3 and n != "Booking.__init__"}
    assert not too_many, f"the clump is still travelling as loose values: {too_many}"


# ---- new requirement: a booking that ends before it starts is rejected, in one place ----

@pytest.mark.parametrize("start,end", [("10:00", "09:00"), ("10:00", "10:00")])
def test_invalid_booking_is_rejected(start, end):
    with pytest.raises(ValueError):
        exercise.conflict_report([row("Ada", start, end)])
    with pytest.raises(ValueError):
        exercise.Booking("Ada", "2026-03-02", 600, 540)
