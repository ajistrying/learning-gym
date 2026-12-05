import ast
import inspect
import io
import tokenize
from datetime import date

import pytest

import exercise

FRI, SAT, MON, TUE, WED = date(2026, 4, 3), date(2026, 4, 4), date(2026, 4, 6), date(2026, 4, 7), date(2026, 4, 8)
EASTER_MONDAY = {MON}


# Rename-tolerant: the characterization tests must pass before AND after the rename.
def due(*args):
    return (getattr(exercise, "sla_due_date", None) or exercise.calc)(*args)


def overdue(*args):
    return (getattr(exercise, "is_overdue", None) or exercise.f2)(*args)


# ---- characterization ----

@pytest.mark.parametrize("opened,days,holidays,expected", [
    (FRI, 1, set(), MON),                   # weekend skipped
    (FRI, 1, EASTER_MONDAY, TUE),           # holiday skipped
    (SAT, 1, set(), MON),                   # opened on a weekend
    (FRI, 3, EASTER_MONDAY, date(2026, 4, 9)),
    (WED, 0, set(), WED),                   # zero days: due the day it was opened
])
def test_due_date(opened, days, holidays, expected):
    assert due(opened, days, holidays) == expected


@pytest.mark.parametrize("priority,today,expected", [
    ("p1", TUE, False), ("p1", WED, True),
    ("p2", date(2026, 4, 9), False), ("p2", date(2026, 4, 10), True),
    ("p3", date(2026, 4, 13), False), ("whatever", date(2026, 4, 14), True),
])
def test_overdue(priority, today, expected):
    assert overdue({"priority": priority, "opened_on": FRI}, today, EASTER_MONDAY) is expected


# ---- structure: the code explains itself ----

EXPECTED_SIGNATURES = {
    "sla_due_date": ["opened_on", "business_days", "holidays"],
    "is_business_day": ["day", "holidays"],
    "sla_business_days": ["priority"],
    "is_overdue": ["ticket", "today", "holidays"],
}


@pytest.mark.parametrize("name,params", EXPECTED_SIGNATURES.items())
def test_named_functions(name, params):
    assert hasattr(exercise, name), f"missing {name}"
    assert list(inspect.signature(getattr(exercise, name)).parameters) == params


def test_old_names_are_gone():
    assert not hasattr(exercise, "calc") and not hasattr(exercise, "f2")


def test_no_comments_left():
    tokens = tokenize.generate_tokens(io.StringIO(inspect.getsource(exercise)).readline)
    comments = [t.string for t in tokens if t.type == tokenize.COMMENT]
    assert not comments, f"names should make these redundant: {comments}"


def test_no_single_letter_names():
    tree = ast.parse(inspect.getsource(exercise))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    short = sorted(n for n in names if len(n) == 1 and n != "_")
    assert not short, f"single-letter names: {short}"


def test_is_business_day():
    assert exercise.is_business_day(FRI, set()) is True
    assert exercise.is_business_day(SAT, set()) is False
    assert exercise.is_business_day(MON, EASTER_MONDAY) is False


# ---- new requirement: "p0" tickets are due the same day ----

def test_p0_priority():
    assert [exercise.sla_business_days(p) for p in ["p0", "p1", "p2", "p3"]] == [0, 1, 3, 5]
    assert exercise.is_overdue({"priority": "p0", "opened_on": TUE}, TUE, set()) is False
    assert exercise.is_overdue({"priority": "p0", "opened_on": TUE}, WED, set()) is True
