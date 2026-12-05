"""Human-friendly durations like "1h30m". Read-only: you write tests for this in exercise.py."""
import re

_PATTERN = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?")


def format_duration(seconds: int) -> str:
    """Format whole seconds as hours, minutes and seconds, largest unit first.

    Zero parts are left out: 3600 -> "1h", 3601 -> "1h1s", 90 -> "1m30s". 0 -> "0s".
    Minutes and seconds in the output are always below 60 (no "1h61m").
    Raises ValueError("seconds must be non-negative") for negative input.
    """
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    if seconds == 0:
        return "0s"
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return "".join(f"{n}{unit}" for n, unit in ((h, "h"), (m, "m"), (s, "s")) if n)


def parse_duration(text: str) -> int:
    """Parse "1h30m", "45s", "2h5s", "90m"... back into seconds.

    Units must appear in the order h, m, s, each at most once; values are plain digits.
    Raises ValueError("empty duration") for "" and ValueError("invalid duration: ...") for
    anything else that doesn't match, e.g. "1x", "30m1h", "1m2m", "h".
    """
    if text == "":
        raise ValueError("empty duration")
    if not re.fullmatch(r"(\d+[hms])+", text):
        raise ValueError(f"invalid duration: {text!r}")
    total, last = 0, -1
    for num, unit in re.findall(r"(\d+)([hms])", text):
        rank = "hms".index(unit)
        if rank < last:
            raise ValueError(f"invalid duration: {text!r}")
        last = rank
        total += int(num) * (3600, 60, 1)[rank]
    return total
