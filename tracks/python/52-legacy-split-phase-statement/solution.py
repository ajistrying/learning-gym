"""The monthly member statement, split into calculate (phase 1) and render (phase 2)."""

from dataclasses import dataclass

RATES = {"desk": 800, "meeting": 3500, "booth": 1200}  # cents per hour
PRO_FREE_DESK_HOURS = 10
LONG_MEETING_HOURS = 4
LONG_MEETING_REBATE = 1000  # per hour beyond LONG_MEETING_HOURS
PRO_DISCOUNT_ABOVE = 20000


@dataclass(frozen=True)
class StatementLine:
    label: str
    hours: int
    amount: int  # cents


@dataclass(frozen=True)
class StatementData:
    member: str
    month: str
    lines: tuple[StatementLine, ...]
    discount: int
    points: int

    @property
    def subtotal(self) -> int:
        return sum(line.amount for line in self.lines)

    @property
    def total(self) -> int:
        return self.subtotal - self.discount


# ---- phase 1: calculate ----

def _room_price(room: str, hours: int) -> int:
    if room not in RATES:
        raise ValueError(f"unknown room: {room}")
    amount = hours * RATES[room]
    if room == "meeting" and hours > LONG_MEETING_HOURS:
        amount -= (hours - LONG_MEETING_HOURS) * LONG_MEETING_REBATE
    return amount


def _points(booking: dict) -> int:
    if booking.get("late_cancel"):
        return 0
    bonus = 2 if booking["room"] == "meeting" and booking["hours"] >= 3 else 0
    return booking["hours"] + bonus


def _lines(bookings: list[dict], free_desk_hours: int) -> list[StatementLine]:
    lines = []
    for b in bookings:
        room, hours, billable = b["room"], b["hours"], b["hours"]
        if room == "desk":
            billable, free_desk_hours = max(0, hours - free_desk_hours), max(0, free_desk_hours - hours)
        amount = _room_price(room, billable)
        if b.get("late_cancel"):
            lines.append(StatementLine(f"{room} (late cancel)", hours, amount // 2))
        else:
            lines.append(StatementLine(room, hours, amount))
    return lines


def build_statement(member: dict, month: str, bookings: list[dict]) -> StatementData:
    pro = member["plan"] == "pro"
    lines = tuple(_lines(bookings, PRO_FREE_DESK_HOURS if pro else 0))
    subtotal = sum(line.amount for line in lines)
    discount = subtotal // 10 if pro and subtotal > PRO_DISCOUNT_ABOVE else 0
    return StatementData(member["name"], month, lines, discount, sum(_points(b) for b in bookings))


# ---- phase 2: render ----

def _money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def render_text(data: StatementData) -> str:
    out = f"Statement for {data.member} ({data.month})\n"
    out += "".join(f"  {line.label:<22}{line.hours:>3}h {_money(line.amount):>10}\n" for line in data.lines)
    if data.discount:
        out += f"  {'pro discount':<26} {'-' + _money(data.discount):>10}\n"
    return out + f"Amount owed: {_money(data.total)}\nYou earned {data.points} points\n"


def render_markdown(data: StatementData) -> str:
    rows = [f"| {line.label} | {line.hours} | {_money(line.amount)} |" for line in data.lines]
    if data.discount:
        rows.append(f"| pro discount | | -{_money(data.discount)} |")
    return "\n".join([
        f"# Statement for {data.member} ({data.month})", "",
        "| Booking | Hours | Amount |", "|:--|--:|--:|", *rows, "",
        f"**Amount owed: {_money(data.total)}**", "",
        f"You earned {data.points} points", "",
    ])


def statement(member: dict, month: str, bookings: list[dict]) -> str:
    return render_text(build_statement(member, month, bookings))
