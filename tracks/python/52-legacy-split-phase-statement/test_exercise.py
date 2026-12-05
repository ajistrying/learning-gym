import ast
import copy
import dataclasses
import inspect
import textwrap

import pytest

import exercise

ADA = {"name": "Ada", "plan": "pro"}
ADA_BOOKINGS = [
    {"room": "desk", "hours": 6},
    {"room": "desk", "hours": 8},            # only 4 of the 10 free pro hours are left
    {"room": "meeting", "hours": 6},         # long-session rebate
    {"room": "booth", "hours": 2},
    {"room": "meeting", "hours": 3, "late_cancel": True},
    {"room": "meeting", "hours": 3},
]

CASES = {
    "pro_with_discount": (ADA, "2026-11", ADA_BOOKINGS),
    "flex_late_cancel": ({"name": "Linus", "plan": "flex"}, "2026-10",
                         [{"room": "desk", "hours": 3}, {"room": "booth", "hours": 1, "late_cancel": True}]),
    "pro_all_free": ({"name": "Grace", "plan": "pro"}, "2026-09", [{"room": "desk", "hours": 4}]),
    "empty_month": ({"name": "Grace", "plan": "pro"}, "2026-09", []),
}

EXPECTED_TEXT = {
    "pro_with_discount": """\
Statement for Ada (2026-11)
  desk                    6h       0.00
  desk                    8h      32.00
  meeting                 6h     190.00
  booth                   2h      24.00
  meeting (late cancel)   3h      52.50
  meeting                 3h     105.00
  pro discount                   -40.35
Amount owed: 363.15
You earned 29 points
""",
    "flex_late_cancel": """\
Statement for Linus (2026-10)
  desk                    3h      24.00
  booth (late cancel)     1h       6.00
Amount owed: 30.00
You earned 3 points
""",
    "pro_all_free": """\
Statement for Grace (2026-09)
  desk                    4h       0.00
Amount owed: 0.00
You earned 4 points
""",
    "empty_month": """\
Statement for Grace (2026-09)
Amount owed: 0.00
You earned 0 points
""",
}


# ---- characterization ----

@pytest.mark.parametrize("name", CASES)
def test_statement_text_is_unchanged(name):
    member, month, bookings = CASES[name]
    before = copy.deepcopy(bookings)
    assert exercise.statement(member, month, bookings) == EXPECTED_TEXT[name]
    assert bookings == before


def test_unknown_room_is_rejected():
    with pytest.raises(ValueError, match="unknown room: sauna"):
        exercise.statement(ADA, "2026-11", [{"room": "sauna", "hours": 1}])


# ---- phase 1: calculation produces data ----

def test_statement_data_shape():
    assert dataclasses.is_dataclass(exercise.StatementData)
    assert [f.name for f in dataclasses.fields(exercise.StatementData)] == \
        ["member", "month", "lines", "discount", "points"]
    assert [f.name for f in dataclasses.fields(exercise.StatementLine)] == ["label", "hours", "amount"]


def test_build_statement():
    data = exercise.build_statement(*CASES["pro_with_discount"])
    Line = exercise.StatementLine
    assert data.member == "Ada" and data.month == "2026-11"
    assert data.lines == (Line("desk", 6, 0), Line("desk", 8, 3200), Line("meeting", 6, 19000),
                          Line("booth", 2, 2400), Line("meeting (late cancel)", 3, 5250),
                          Line("meeting", 3, 10500))
    assert (data.subtotal, data.discount, data.total, data.points) == (40350, 4035, 36315, 29)
    with pytest.raises(dataclasses.FrozenInstanceError):
        data.points = 0


def test_unknown_room_fails_in_the_calculation_phase():
    with pytest.raises(ValueError, match="unknown room"):
        exercise.build_statement(ADA, "2026-11", [{"room": "sauna", "hours": 1}])


# ---- phase 2: rendering only formats ----

def hand_made():
    Line = exercise.StatementLine
    return exercise.StatementData("Barbara", "2026-12", (Line("booth", 1, 1200), Line("desk", 12, 9600)),
                                  discount=500, points=13)


def test_render_text_needs_only_the_data():
    assert exercise.render_text(hand_made()) == """\
Statement for Barbara (2026-12)
  booth                   1h      12.00
  desk                   12h      96.00
  pro discount                    -5.00
Amount owed: 103.00
You earned 13 points
"""


@pytest.mark.parametrize("name", ["render_text", "render_markdown"])
def test_renderers_do_no_pricing(name):
    fn = getattr(exercise, name)
    assert len(inspect.signature(fn).parameters) == 1, f"{name}(data) takes only the statement data"
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not names & {"RATES", "PRO_FREE_DESK_HOURS", "build_statement"}, \
        f"{name} should format data, not compute it"
    strings = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    assert not strings & {"plan", "late_cancel", "room"}, f"{name} should not read the raw input"


# ---- the new requirement: Markdown for the portal ----

def test_render_markdown():
    data = exercise.build_statement(*CASES["pro_with_discount"])
    assert exercise.render_markdown(data) == """\
# Statement for Ada (2026-11)

| Booking | Hours | Amount |
|:--|--:|--:|
| desk | 6 | 0.00 |
| desk | 8 | 32.00 |
| meeting | 6 | 190.00 |
| booth | 2 | 24.00 |
| meeting (late cancel) | 3 | 52.50 |
| meeting | 3 | 105.00 |
| pro discount | | -40.35 |

**Amount owed: 363.15**

You earned 29 points
"""


def test_render_markdown_without_discount_or_lines():
    data = exercise.build_statement(*CASES["empty_month"])
    assert exercise.render_markdown(data) == """\
# Statement for Grace (2026-09)

| Booking | Hours | Amount |
|:--|--:|--:|

**Amount owed: 0.00**

You earned 0 points
"""
