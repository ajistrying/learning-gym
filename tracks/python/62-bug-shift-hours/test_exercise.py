import inspect
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from exercise import Shift, hours_worked, is_upcoming, make_shift, payslip_line, to_utc, weekly_hours

NY = "America/New_York"


def test_ordinary_shift_and_validation():
    # passes before the fix too: keep it passing
    shift = make_shift("ana", NY, "2026-06-10T09:00", "2026-06-10T17:30")
    assert hours_worked(shift) == 8.5
    assert to_utc(shift)[0] == datetime(2026, 6, 10, 13, 0, tzinfo=timezone.utc)
    with pytest.raises(ValueError):
        Shift("ana", datetime(2026, 6, 10, 9), datetime(2026, 6, 10, 17))


def test_upcoming_with_an_explicit_now():
    # passes before the fix too
    shift = make_shift("ana", NY, "2026-06-10T09:00", "2026-06-10T17:00")
    assert is_upcoming(shift, now=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc))      # 08:00 in NY
    assert not is_upcoming(shift, now=datetime(2026, 6, 10, 14, 0, tzinfo=timezone.utc))  # 10:00 in NY


@pytest.mark.parametrize(
    ("tz", "start", "end", "hours"),
    [
        (NY, "2026-03-07T22:00", "2026-03-08T06:00", 7.0),                 # clocks jump 02:00 -> 03:00
        (NY, "2026-10-31T22:00", "2026-11-01T06:00", 9.0),                 # clocks fall back 02:00 -> 01:00
        ("Europe/London", "2026-03-28T20:00", "2026-03-29T04:00", 7.0),   # BST starts 01:00 -> 02:00
        ("Asia/Tokyo", "2026-03-07T22:00", "2026-03-08T06:00", 8.0),      # no DST in Japan
    ],
)
def test_night_shifts_across_clock_changes(tz, start, end, hours):
    assert hours_worked(make_shift("ana", tz, start, end)) == hours


def test_weekly_overtime_includes_the_dst_night():
    shifts = [make_shift("bo", NY, f"2026-03-0{d}T09:00", f"2026-03-0{d}T17:00") for d in range(2, 7)]  # 5 x 8h
    shifts.append(make_shift("bo", NY, "2026-03-07T22:00", "2026-03-08T06:00"))                         # 7h
    shifts.append(make_shift("cy", NY, "2026-03-07T22:00", "2026-03-08T06:00"))
    assert weekly_hours(shifts) == {
        "bo": {"total": 47.0, "regular": 40, "overtime": 7.0},
        "cy": {"total": 7.0, "regular": 7.0, "overtime": 0.0},
    }


def test_payslip_line_shows_actual_hours():
    line = payslip_line(make_shift("ana", NY, "2026-03-07T22:00", "2026-03-08T06:00"))
    assert line == "2026-03-07 22:00-06:00 EST/EDT  7.00h"


def test_upcoming_defaults_to_the_current_time():
    future = make_shift("ana", "Europe/Berlin", "2099-01-05T09:00", "2099-01-05T17:00")
    past = make_shift("ana", "Europe/Berlin", "2020-01-06T09:00", "2020-01-06T17:00")
    assert is_upcoming(future) is True
    assert is_upcoming(past) is False


def test_public_api_unchanged():
    assert list(inspect.signature(is_upcoming).parameters) == ["shift", "now"]
    assert list(inspect.signature(hours_worked).parameters) == ["shift"]
    assert make_shift("a", NY, "2026-01-01T09:00", "2026-01-01T10:00").start.tzinfo == ZoneInfo(NY)
