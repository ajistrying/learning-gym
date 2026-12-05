"""Meeting-room booking: finds double bookings in tomorrow's calendar export.

`room, day, start, end` travel together through every function, as four loose values. `overlaps`
takes eight positional arguments; swap two and it still runs, just wrongly.

TODO (see lesson.md): introduce a frozen `Booking` dataclass, move `overlaps` and `describe` onto it,
then reject bookings that end before they start.
"""


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def _clock(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def parse_booking(row: dict) -> tuple[str, str, int, int]:
    return row["room"], row["day"], _minutes(row["start"]), _minutes(row["end"])


def overlaps(room_a, day_a, start_a, end_a, room_b, day_b, start_b, end_b) -> bool:
    return room_a == room_b and day_a == day_b and start_a < end_b and start_b < end_a


def describe(room, day, start, end) -> str:
    return f"{room} {day} {_clock(start)}-{_clock(end)}"


def conflict_report(rows: list[dict]) -> list[str]:
    bookings = [parse_booking(row) for row in rows]
    lines = []
    for i, (room_a, day_a, start_a, end_a) in enumerate(bookings):
        for room_b, day_b, start_b, end_b in bookings[i + 1:]:
            if overlaps(room_a, day_a, start_a, end_a, room_b, day_b, start_b, end_b):
                lines.append(f"{describe(room_a, day_a, start_a, end_a)} clashes with "
                             f"{describe(room_b, day_b, start_b, end_b)}")
    return lines
