import inspect

import pytest

import exercise

ENTRIES = [("ada", 30), ("bob", 20), ("ada", 15), ("cy", 40), ("bob", 5)]
RATES = {"ada": 2000, "bob": 1500, "cy": 1001, "dee": 3000}   # dee has a rate but no hours this week

# ---- characterization: pay must not change ----

def test_run_payroll():
    assert exercise.run_payroll(ENTRIES, RATES) == {
        "ada": 40 * 2000 + 5 * 3000,   # 45 hours: 5 overtime at 1.5x
        "bob": 25 * 1500,
        "cy": 40 * 1001,
    }


def test_overtime_is_floored_to_whole_cents():
    assert exercise.run_payroll([("eve", 41)], {"eve": 1001}) == {"eve": 40 * 1001 + 1501}


def test_empty_week():
    assert exercise.run_payroll([], RATES) == {}


# ---- structure: invalid order is impossible ----

def test_constructor_takes_everything_it_needs():
    assert list(inspect.signature(exercise.PayrollRun).parameters) == ["entries", "rates"]
    with pytest.raises(TypeError):
        exercise.PayrollRun()


def test_payslips_is_the_only_public_method():
    public = {name for name, _ in inspect.getmembers(exercise.PayrollRun, callable) if not name.startswith("_")}
    assert public == {"payslips"}, f"steps a caller could forget or reorder: {sorted(public - {'payslips'})}"


def test_payslips_can_be_called_repeatedly():
    run = exercise.PayrollRun(ENTRIES, RATES)
    assert run.payslips() == run.payslips() == exercise.run_payroll(ENTRIES, RATES)


def test_run_is_not_affected_by_later_changes_to_the_inputs():
    entries, rates = list(ENTRIES), dict(RATES)
    run = exercise.PayrollRun(entries, rates)
    entries.append(("ada", 100))
    rates["ada"] = 1
    assert run.payslips()["ada"] == 40 * 2000 + 5 * 3000


# ---- new requirement: a missing rate fails at construction, not halfway through payslips ----

def test_missing_rate_is_rejected_up_front():
    with pytest.raises(ValueError, match="bob"):
        exercise.PayrollRun([("ada", 10), ("bob", 10)], {"ada": 2000})
