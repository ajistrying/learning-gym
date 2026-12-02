import builtins

import pytest

from exercise import averages, format_report, parse_scores, run


@pytest.fixture
def no_io(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("pure functions must not do I/O")
    monkeypatch.setattr(builtins, "open", boom)
    monkeypatch.setattr(builtins, "print", boom)


def test_parse_scores(no_io):
    lines = ["# header", "ann, 10", "", "bob,7 ", " ann ,20"]
    assert parse_scores(lines) == {"ann": [10, 20], "bob": [7]}


def test_averages(no_io):
    assert averages({"bob": [7], "ann": [10, 20], "cy": [15]}) == [
        ("ann", 15.0), ("cy", 15.0), ("bob", 7.0)]
    assert averages({"x": [1, 2, 2]}) == [("x", 1.7)]


def test_format_report(no_io):
    assert format_report([("ann", 15.0), ("bob", 7.25)]) == "ann: 15.0\nbob: 7.2"
    assert format_report([]) == ""


def test_run(tmp_path, capsys):
    p = tmp_path / "scores.csv"
    p.write_text("ann,10\nbob,7\nann,20\n")
    assert run(p) == "ann: 15.0\nbob: 7.0"
    assert capsys.readouterr().out == "ann: 15.0\nbob: 7.0\n"
