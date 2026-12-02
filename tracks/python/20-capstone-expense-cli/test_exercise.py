import json
from datetime import date
from typing import Protocol

import pytest

from exercise import ExpenseRepository, InMemoryExpenseRepository, JsonExpenseRepository, main

TODAY = date(2026, 3, 5)


@pytest.fixture
def run(capsys):
    """Run the CLI against one shared in-memory repo; return (exit_code, stdout, stderr)."""
    repo = InMemoryExpenseRepository()

    def _run(*argv):
        code = main(list(argv), repo=repo, today=lambda: TODAY)
        out = capsys.readouterr()
        return code, out.out, out.err
    return _run


def test_protocol():
    assert Protocol in ExpenseRepository.__mro__


def test_add(run):
    assert run("add", "12.5", "Food", "lunch") == (0, "Added #1: 12.50 food (lunch)\n", "")
    assert run("add", "3", "bus", "--date", "2026-02-28") == (0, "Added #2: 3.00 bus\n", "")


def test_list(run):
    assert run("list") == (0, "No expenses.\n", "")
    run("add", "12.5", "food", "lunch")
    run("add", "3", "bus", "--date", "2026-02-28")
    code, out, _ = run("list")
    assert out == "#1 2026-03-05 food 12.50 lunch\n#2 2026-02-28 bus 3.00\n"
    assert run("list", "--category", "BUS")[1] == "#2 2026-02-28 bus 3.00\n"


def test_summary(run):
    run("add", "12.5", "food")
    run("add", "7.5", "food")
    run("add", "3", "bus", "--date", "2026-02-28")
    assert run("summary") == (0, "bus: 3.00\nfood: 20.00\ntotal: 23.00\n", "")
    assert run("summary", "--month", "2026-02")[1] == "bus: 3.00\ntotal: 3.00\n"
    assert run("summary", "--month", "2025-01")[1] == "No expenses.\n"


def test_errors_go_to_stderr(run):
    code, out, err = run("add", "-4", "food")
    assert code == 1 and out == "" and err.startswith("error: ")
    assert run("add", "4", "   ")[0] == 1
    assert run("summary", "--month", "March")[0] == 1
    assert run("list") == (0, "No expenses.\n", "")


def test_json_storage_end_to_end(tmp_path, capsys):
    db = str(tmp_path / "e.json")
    assert main(["--db", db, "add", "9.99", "books", "novel"], today=lambda: TODAY) == 0
    assert main(["--db", db, "add", "1", "bus"], today=lambda: TODAY) == 0
    capsys.readouterr()
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "#1 2026-03-05 books 9.99 novel\n#2 2026-03-05 bus 1.00\n"
    rows = json.loads((tmp_path / "e.json").read_text())
    assert rows[0]["spent_on"] == "2026-03-05" and rows[0]["amount"] == 999


def test_json_repo_new_instance_sees_data(tmp_path):
    from domain import Expense
    path = tmp_path / "x.json"
    assert JsonExpenseRepository(path).all() == [] and JsonExpenseRepository(path).next_id() == 1
    JsonExpenseRepository(path).add(Expense(1, 100, "food", TODAY))
    assert JsonExpenseRepository(path).all() == [Expense(1, 100, "food", TODAY)]
    assert JsonExpenseRepository(path).next_id() == 2


def test_default_db_path(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "1", "x"], today=lambda: TODAY) == 0
    assert (tmp_path / "expenses.json").exists()
