import copy
import dataclasses
import inspect

import pytest

import exercise

ROWS = [
    {"name": "rent", "amount": 1200, "category": "home"},
    {"name": "coffee", "amount": 4, "category": "food"},
    {"name": "groceries", "amount": 230, "category": "food"},
    {"name": "internet", "amount": 60, "category": "home"},
]


def opts(**kw):
    return exercise.ExportOptions(**kw)


# ---- the parameter object ----

def test_options_defaults_and_frozen():
    o = opts(columns=("name",))
    assert (o.sort_by, o.descending, o.limit) == (None, False, None)
    with pytest.raises(dataclasses.FrozenInstanceError):
        o.limit = 3


@pytest.mark.parametrize("kw", [
    {"columns": ()},
    {"columns": ("name",), "limit": -1},
    {"columns": ("name",), "descending": True},   # descending without sort_by is meaningless
])
def test_options_validate_once(kw):
    with pytest.raises(ValueError):
        opts(**kw)


def test_select_rows_sorts_limits_and_does_not_mutate():
    before = copy.deepcopy(ROWS)
    picked = exercise.select_rows(ROWS, opts(columns=("name",), sort_by="amount", descending=True, limit=2))
    assert [r["name"] for r in picked] == ["rent", "groceries"]
    assert exercise.select_rows(ROWS, opts(columns=("name",))) == ROWS
    assert exercise.select_rows(ROWS, opts(columns=("name",), limit=0)) == []
    assert ROWS == before


# ---- same output as the legacy export() (characterization) ----

def test_csv_matches_legacy():
    # legacy: export(ROWS, True, True, "amount", False, None, ["name", "amount"])
    assert exercise.to_csv(ROWS, opts(columns=("name", "amount"), sort_by="amount")) == (
        "name,amount\ncoffee,4\ninternet,60\ngroceries,230\nrent,1200\n")


def test_csv_without_header():
    # legacy: export(ROWS, True, False, "amount", True, 3, ["name", "amount"])
    o = opts(columns=("name", "amount"), sort_by="amount", descending=True, limit=3)
    assert exercise.to_csv(ROWS, o, header=False) == "rent,1200\ngroceries,230\ninternet,60\n"


def test_markdown_matches_legacy():
    # legacy: export(ROWS, False, True, None, False, 2, ["category", "name"])
    assert exercise.to_markdown(ROWS, opts(columns=("category", "name"), limit=2)) == (
        "| category | name |\n|---|---|\n| home | rent |\n| food | coffee |\n")


# ---- structure ----

def test_flag_function_is_gone():
    assert not hasattr(exercise, "export")


def test_signatures_are_short_and_honest():
    assert list(inspect.signature(exercise.to_markdown).parameters) == ["rows", "options"]
    csv = inspect.signature(exercise.to_csv).parameters
    assert list(csv)[:2] == ["rows", "options"]
    assert csv["header"].kind is inspect.Parameter.KEYWORD_ONLY, "a remaining flag must be keyword-only"
