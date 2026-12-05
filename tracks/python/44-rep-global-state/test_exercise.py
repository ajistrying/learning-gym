import ast
import dataclasses
import inspect
from concurrent.futures import ThreadPoolExecutor

import pytest

import exercise

ITEMS = [("Coffee", 350), ("Croissant", 275)]

# ---- characterization: default-store output must not change ----

def test_format_money_default():
    assert exercise.format_money(1234) == "$12.34"
    assert exercise.format_money(5) == "$0.05"


def test_default_receipt():
    assert exercise.receipt(ITEMS) == (
        "Coffee           $3.50\n"
        "Croissant        $2.75\n"
        "Tax              $0.00\n"
        "TOTAL            $6.25"
    )


def test_empty_receipt():
    assert exercise.receipt([]).splitlines()[-1] == "TOTAL            $0.00"


# ---- structure: no shared mutable state ----

def test_no_global_statements_and_no_configure():
    tree = ast.parse(inspect.getsource(exercise))
    assert not [n for n in ast.walk(tree) if isinstance(n, (ast.Global, ast.Nonlocal))], "drop `global`"
    assert not hasattr(exercise, "configure"), "configure() mutates shared state: remove it"


def test_no_module_level_mutable_containers():
    mutable = {name for name, value in vars(exercise).items()
               if not name.startswith("__") and isinstance(value, (dict, list, set))}
    assert not mutable, f"module-level mutable state: {sorted(mutable)}"


def test_store_config_is_a_frozen_value():
    cfg = exercise.StoreConfig()
    assert (cfg.currency, cfg.tax_rate) == ("$", 0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        cfg.tax_rate = 5


# ---- new requirement: many stores in one process, at the same time ----

def test_store_config_is_passed_explicitly():
    berlin = exercise.StoreConfig(currency="€", tax_rate=19)
    assert exercise.format_money(1234, "€") == "€12.34"
    assert exercise.receipt(ITEMS, berlin).splitlines()[-2:] == ["Tax              €1.18", "TOTAL            €7.43"]
    assert exercise.receipt(ITEMS).endswith("$6.25"), "the default store is unaffected"


def test_concurrent_stores_do_not_leak_into_each_other():
    berlin = exercise.StoreConfig(currency="€", tax_rate=19)
    jobs = [(ITEMS, berlin if i % 2 else exercise.StoreConfig()) for i in range(200)]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda job: exercise.receipt(*job), jobs))
    assert all(r.endswith("€7.43" if i % 2 else "$6.25") for i, r in enumerate(results))
