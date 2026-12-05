"""Support desk SLA: when is a ticket due, and is it overdue?"""
from datetime import date, timedelta

SATURDAY = 5
SLA_BUSINESS_DAYS = {"p0": 0, "p1": 1, "p2": 3}
DEFAULT_SLA_BUSINESS_DAYS = 5


def is_business_day(day: date, holidays: set[date]) -> bool:
    return day.weekday() < SATURDAY and day not in holidays


def sla_due_date(opened_on: date, business_days: int, holidays: set[date]) -> date:
    due = opened_on
    remaining = business_days
    while remaining > 0:
        due += timedelta(days=1)
        if is_business_day(due, holidays):
            remaining -= 1
    return due


def sla_business_days(priority: str) -> int:
    return SLA_BUSINESS_DAYS.get(priority, DEFAULT_SLA_BUSINESS_DAYS)


def is_overdue(ticket: dict, today: date, holidays: set[date]) -> bool:
    allowed = sla_business_days(ticket["priority"])
    return today > sla_due_date(ticket["opened_on"], allowed, holidays)
