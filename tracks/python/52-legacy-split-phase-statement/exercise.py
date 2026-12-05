"""Legacy: the co-working space's monthly member statement.

statement() works out what a member owes and builds the text at the same time, in one loop.
Members now want the statement in the web portal, as Markdown. Copy-pasting the loop would
duplicate every pricing rule. Split it into two phases first (see lesson.md).
"""

RATES = {"desk": 800, "meeting": 3500, "booth": 1200}  # cents per hour
PRO_FREE_DESK_HOURS = 10


def statement(member, month, bookings):
    # member = {"name": "Ada", "plan": "pro" | "flex"}
    # bookings = [{"room": "meeting", "hours": 3, "late_cancel": False}, ...]
    total = 0
    points = 0
    free_left = PRO_FREE_DESK_HOURS if member["plan"] == "pro" else 0
    result = "Statement for %s (%s)\n" % (member["name"], month)
    for b in bookings:
        hours = b["hours"]
        if b["room"] == "desk":
            billable = hours
            if free_left > 0:
                if hours <= free_left:
                    billable = 0
                    free_left -= hours
                else:
                    billable = hours - free_left
                    free_left = 0
            amount = billable * RATES["desk"]
        elif b["room"] == "meeting":
            amount = hours * RATES["meeting"]
            if hours > 4:
                amount -= (hours - 4) * 1000  # long sessions get cheaper after 4h
        elif b["room"] == "booth":
            amount = hours * RATES["booth"]
        else:
            raise ValueError("unknown room: %s" % b["room"])
        label = b["room"]
        if b.get("late_cancel"):
            amount = amount // 2
            label = b["room"] + " (late cancel)"
        else:
            points += hours
            if b["room"] == "meeting" and hours >= 3:
                points += 2
        result += "  %-22s%3dh %10s\n" % (label, hours, "%d.%02d" % (amount // 100, amount % 100))
        total += amount
    if member["plan"] == "pro" and total > 20000:
        discount = total // 10
        result += "  %-26s %10s\n" % ("pro discount", "-%d.%02d" % (discount // 100, discount % 100))
        total -= discount
    result += "Amount owed: %d.%02d\n" % (total // 100, total % 100)
    result += "You earned %d points\n" % points
    return result


# TODO (see lesson.md): StatementLine and StatementData, build_statement (phase 1),
# render_text (phase 2), statement = render_text(build_statement(...)), then render_markdown.
