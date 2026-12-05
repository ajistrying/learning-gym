import ast
import inspect
import textwrap
from typing import Protocol

import pytest

import exercise

# ---- characterization: today's answers must not change ----

@pytest.mark.parametrize("plan,seats,cents", [
    ("free", 3, 0), ("pro", 1, 1200), ("pro", 10, 12000),
    ("enterprise", 10, 50000), ("enterprise", 100, 90000),
])
def test_monthly_bill(plan, seats, cents):
    assert exercise.monthly_bill(plan, seats) == cents


def test_free_plan_seat_limit():
    with pytest.raises(ValueError):
        exercise.monthly_bill("free", 4)


@pytest.mark.parametrize("plan,feature,ok", [
    ("free", "projects", True), ("free", "api", False),
    ("pro", "api", True), ("pro", "sso", False),
    ("enterprise", "sso", True),
])
def test_can_use(plan, feature, ok):
    assert exercise.can_use(plan, feature) is ok


def test_sla():
    assert [exercise.support_sla_hours(p) for p in ["free", "pro", "enterprise"]] == [None, 24, 1]


@pytest.mark.parametrize("call", [
    lambda: exercise.monthly_bill("gold", 1),
    lambda: exercise.can_use("gold", "api"),
    lambda: exercise.support_sla_hours("gold"),
])
def test_unknown_plan(call):
    with pytest.raises(ValueError):
        call()


# ---- structure ----

def test_plan_is_a_protocol_and_classes_exist():
    assert Protocol in exercise.Plan.__mro__
    for cls in (exercise.FreePlan, exercise.ProPlan, exercise.EnterprisePlan):
        assert all(callable(getattr(cls, m, None)) for m in ("price", "allows", "sla_hours")), cls


def test_registry():
    assert isinstance(exercise.PLANS["pro"], exercise.ProPlan)
    assert isinstance(exercise.get_plan("free"), exercise.FreePlan)
    with pytest.raises(ValueError):
        exercise.get_plan("gold")


@pytest.mark.parametrize("name", ["monthly_bill", "can_use", "support_sla_hours"])
def test_public_functions_no_longer_branch(name):
    tree = ast.parse(textwrap.dedent(inspect.getsource(getattr(exercise, name))))
    branches = [n for n in ast.walk(tree) if isinstance(n, (ast.If, ast.Match, ast.IfExp))]
    assert not branches, f"{name} still switches on the plan code"


class StudentPlan:
    def price(self, seats: int) -> int:
        return 300 * seats

    def allows(self, feature: str) -> bool:
        return feature == "projects"

    def sla_hours(self) -> int | None:
        return None


def test_new_plan_without_editing_existing_code(monkeypatch):
    monkeypatch.setattr(exercise, "PLANS", dict(exercise.PLANS))  # keep other tests isolated
    exercise.register_plan("student", StudentPlan())
    assert exercise.monthly_bill("student", 2) == 600
    assert exercise.can_use("student", "api") is False
    assert exercise.support_sla_hours("student") is None
