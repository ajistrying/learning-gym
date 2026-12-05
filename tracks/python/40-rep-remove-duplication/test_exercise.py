import ast
import inspect
import textwrap

import pytest

import exercise

ROW_FUNCTIONS = ["customer_row", "lead_row", "partner_row"]

# ---- characterization: today's rows must not change ----

def test_customer_row():
    c = {"id": 7, "name": "  ada   LOVELACE ", "email": " Ada@Example.COM ", "plan": "pro"}
    assert exercise.customer_row(c) == "customer,7,Ada Lovelace,ada@example.com,pro"


def test_lead_row_defaults_source():
    lead = {"id": 12, "name": "grace hopper", "email": "grace@navy.mil", "source": ""}
    assert exercise.lead_row(lead) == "lead,12,Grace Hopper,grace@navy.mil,unknown"
    assert exercise.lead_row(lead | {"source": "webinar"}).endswith(",webinar")


def test_partner_row():
    p = {"id": 3, "contact_name": "linus\ttorvalds", "contact_email": "LINUS@kernel.org", "company": "Kernel Ltd"}
    assert exercise.partner_row(p) == "partner,3,Linus Torvalds,linus@kernel.org,Kernel Ltd"


@pytest.mark.parametrize("call", [
    lambda: exercise.customer_row({"id": 1, "name": "x", "email": "no-at-sign", "plan": "free"}),
    lambda: exercise.lead_row({"id": 1, "name": "x", "email": "a@b@c"}),
    lambda: exercise.partner_row({"id": 1, "contact_name": "x", "contact_email": "", "company": "y"}),
])
def test_invalid_email_is_rejected(call):
    with pytest.raises(ValueError, match="invalid email"):
        call()


# ---- structure: one copy of the rules ----

def _tree(fn):
    return ast.parse(textwrap.dedent(inspect.getsource(fn)))


def test_helpers_exist():
    assert exercise.clean_name("  mary  shelley ") == "Mary Shelley"
    assert exercise.clean_email(" MARY@Example.com") == "mary@example.com"


@pytest.mark.parametrize("name", ROW_FUNCTIONS)
def test_row_functions_delegate_cleaning(name):
    tree = _tree(getattr(exercise, name))
    called = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert {"clean_name", "clean_email"} <= called, f"{name} must call clean_name and clean_email"
    methods = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    leftovers = methods & {"split", "title", "strip", "lower", "count"}
    assert not leftovers, f"{name} still cleans by hand: {sorted(leftovers)}"
    assert not any(isinstance(n, ast.Raise) for n in ast.walk(tree)), f"{name} still validates emails itself"


# ---- new requirement: drop plus-addressing, once ----

def test_clean_email_drops_plus_tag():
    assert exercise.clean_email(" Ada+Newsletter@Example.com ") == "ada@example.com"


@pytest.mark.parametrize("name,record", [
    ("customer_row", {"id": 1, "name": "a", "email": "a+x@b.com", "plan": "free"}),
    ("lead_row", {"id": 1, "name": "a", "email": "a+x@b.com"}),
    ("partner_row", {"id": 1, "contact_name": "a", "contact_email": "a+x@b.com", "company": "c"}),
])
def test_every_export_drops_plus_tag(name, record):
    assert ",a@b.com," in getattr(exercise, name)(record)
