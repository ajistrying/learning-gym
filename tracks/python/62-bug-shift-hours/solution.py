"""Shift hours for payroll.

The scheduling UI stores each shift as aware datetimes in the site's local time zone (IANA name, via
zoneinfo). Payroll pays for hours actually worked; anything above 40 hours in a week is overtime.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

WEEKLY_REGULAR_HOURS = 40


@dataclass(frozen=True)
class Shift:
    worker: str
    start: datetime  # aware, site-local
    end: datetime  # aware, site-local

    def __post_init__(self) -> None:
        if self.start.tzinfo is None or self.end.tzinfo is None:
            raise ValueError("shift times must be timezone-aware")
        if self.end <= self.start:
            raise ValueError("shift must end after it starts")


def make_shift(worker: str, site_tz: str, start: str, end: str) -> Shift:
    """Build a shift from the UI's local wall-clock strings, e.g. '2026-03-07T22:00'."""
    tz = ZoneInfo(site_tz)
    return Shift(worker, datetime.fromisoformat(start).replace(tzinfo=tz), datetime.fromisoformat(end).replace(tzinfo=tz))


def hours_worked(shift: Shift) -> float:
    """Elapsed hours between start and end, as payroll pays them."""
    start_utc, end_utc = to_utc(shift)  # same-zone subtraction ignores DST; compare instants in UTC
    return (end_utc - start_utc) / timedelta(hours=1)


def weekly_hours(shifts: list[Shift]) -> dict[str, dict[str, float]]:
    """Per worker: total, regular and overtime hours for one week of shifts."""
    totals: dict[str, float] = {}
    for shift in shifts:
        totals[shift.worker] = totals.get(shift.worker, 0.0) + hours_worked(shift)
    return {
        worker: {
            "total": total,
            "regular": min(total, WEEKLY_REGULAR_HOURS),
            "overtime": max(total - WEEKLY_REGULAR_HOURS, 0.0),
        }
        for worker, total in sorted(totals.items())
    }


def is_upcoming(shift: Shift, now: datetime | None = None) -> bool:
    """True if the shift hasn't started yet. `now` defaults to the current time."""
    now = now or datetime.now(timezone.utc)  # aware, so it compares with aware shift times
    return shift.start > now


def payslip_line(shift: Shift) -> str:
    """'2026-03-07 22:00-06:00 EST/EDT  7.00h' in the site's local time."""
    start, end = shift.start, shift.end
    return f"{start:%Y-%m-%d %H:%M}-{end:%H:%M} {start:%Z}/{end:%Z}  {hours_worked(shift):.2f}h"


def to_utc(shift: Shift) -> tuple[datetime, datetime]:
    """Start and end in UTC, for the export to the payroll provider."""
    return shift.start.astimezone(timezone.utc), shift.end.astimezone(timezone.utc)
