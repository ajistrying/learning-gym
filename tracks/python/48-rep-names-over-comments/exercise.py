"""Support desk SLA: when is a ticket due, and is it overdue?

Everything here is correct. You just can't tell what anything is without the comments, and the
comments are already slightly out of date (there is no "p3" any more).

TODO (see lesson.md): rename and extract until the comments are redundant, then delete them.
Then add the new "p0" priority.
"""
from datetime import date, timedelta


def calc(d, n, h):
    # d = the date the ticket was opened
    # n = how many business days the SLA allows
    # h = set of public holidays
    x = d
    c = 0
    while c < n:
        x = x + timedelta(days=1)
        # skip Saturday (5) and Sunday (6)
        if x.weekday() >= 5:
            continue
        # skip public holidays
        if x in h:
            continue
        c += 1
    return x


def f2(t, td, h):
    # t = ticket dict, td = today; True if the ticket is past its SLA
    # p1 gets 1 business day, p2 gets 3, p3 and everything else 5
    p = t["priority"]
    n = 1 if p == "p1" else 3 if p == "p2" else 5
    return td > calc(t["opened_on"], n, h)
