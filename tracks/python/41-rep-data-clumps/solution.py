"""Meeting-room booking: the four values that always travel together are now one Booking."""
from dataclasses import dataclass


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def _clock(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


@dataclass(frozen=True)
class Booking:
    room: str
    day: str
    start: int
    end: int

    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError(f"booking ends before it starts: {self.describe()}")

    def overlaps(self, other: "Booking") -> bool:
        same_place = (self.room, self.day) == (other.room, other.day)
        return same_place and self.start < other.end and other.start < self.end

    def describe(self) -> str:
        return f"{self.room} {self.day} {_clock(self.start)}-{_clock(self.end)}"


def parse_booking(row: dict) -> Booking:
    return Booking(row["room"], row["day"], _minutes(row["start"]), _minutes(row["end"]))


def conflict_report(rows: list[dict]) -> list[str]:
    bookings = [parse_booking(row) for row in rows]
    return [f"{a.describe()} clashes with {b.describe()}"
            for i, a in enumerate(bookings) for b in bookings[i + 1:] if a.overlaps(b)]
