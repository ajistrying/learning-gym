import ast
import inspect
import textwrap
from enum import StrEnum

import pytest

import exercise

# ---- characterization: today's answers must not change ----

@pytest.mark.parametrize("args,expected", [
    ((5, 14, 10, "usr"), "locked"),
    ((5, 15, 10, "usr"), "ok"),        # lockout is over after 15 minutes
    ((4, 0, 10, "usr"), "ok"),
    ((9, 1, 200, "adm"), "locked"),    # lockout wins over expiry
    ((0, 0, 91, "usr"), "expired"),
    ((0, 0, 90, "usr"), "warn"),
    ((0, 0, 77, "usr"), "warn"),
    ((0, 0, 76, "usr"), "ok"),
    ((0, 0, 31, "adm"), "expired"),
    ((0, 0, 10, "adm"), "ok"),
])
def test_status(args, expected):
    assert exercise.account_status(*args) == expected


# ---- structure: names instead of magic values ----

def test_policy_constants():
    assert (exercise.MAX_FAILED_ATTEMPTS, exercise.LOCKOUT_MINUTES, exercise.PASSWORD_MAX_AGE_DAYS,
            exercise.ADMIN_PASSWORD_MAX_AGE_DAYS, exercise.EXPIRY_WARNING_DAYS) == (5, 15, 90, 30, 14)


def test_enums():
    assert issubclass(exercise.AccountStatus, StrEnum) and issubclass(exercise.Role, StrEnum)
    assert {s.name: s.value for s in exercise.AccountStatus} == {
        "OK": "ok", "WARN": "warn", "EXPIRED": "expired", "LOCKED": "locked"}
    assert {r.name: r.value for r in exercise.Role} == {"ADMIN": "adm", "USER": "usr"}


def test_returns_enum_members():
    assert exercise.account_status(5, 0, 0, "usr") is exercise.AccountStatus.LOCKED
    assert exercise.account_status(0, 0, 0, "usr") is exercise.AccountStatus.OK


def test_function_body_has_no_magic_literals():
    tree = ast.parse(textwrap.dedent(inspect.getsource(exercise.account_status)))
    magic = [n.value for n in ast.walk(tree)
             if isinstance(n, ast.Constant) and not isinstance(n.value, bool) and n.value not in (0, 1, None)]
    assert not magic, f"magic values left in account_status: {magic}"


# ---- new requirement: admins are warned EXPIRY_WARNING_DAYS before their (shorter) expiry ----

@pytest.mark.parametrize("age,expected", [(16, "ok"), (17, "warn"), (30, "warn"), (31, "expired")])
def test_admin_expiry_warning(age, expected):
    assert exercise.account_status(0, 0, age, exercise.Role.ADMIN) == expected
