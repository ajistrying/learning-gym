import builtins
import dataclasses
from pathlib import Path

import pytest

import exercise
from exercise import Sale, by_region, parse_sales, render_report, save_report, top_product, total

CSV = """region,product,amount
north,widget,100.0
south,gadget,150.0
north,gadget,50.5
west,widget,100.0
"""

EXPECTED = """Total: 400.50
By region:
  north: 150.50
  south: 150.00
  west: 100.00
Top product: gadget
"""


@pytest.fixture
def no_io(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("only save_report may do I/O")
    monkeypatch.setattr(builtins, "open", boom)
    monkeypatch.setattr(Path, "write_text", boom)


def test_god_class_is_gone():
    assert not hasattr(exercise, "SalesManager")


def test_sale_is_a_frozen_dataclass():
    s = Sale("north", "widget", 1.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.amount = 2.0


def test_parse(no_io):
    sales = parse_sales(CSV)
    assert sales[0] == Sale("north", "widget", 100.0) and len(sales) == 4


def test_stats(no_io):
    sales = parse_sales(CSV)
    assert total(sales) == pytest.approx(400.5)
    assert by_region(sales) == {"north": 150.5, "south": 150.0, "west": 100.0}
    assert list(by_region(sales)) == ["north", "south", "west"]
    assert top_product(sales) == "gadget"
    assert top_product([Sale("r", "b", 1), Sale("r", "a", 1)]) == "a"


def test_report_unchanged(no_io):
    assert render_report(parse_sales(CSV)) == EXPECTED


def test_save(tmp_path):
    p = tmp_path / "report.txt"
    save_report(EXPECTED, p)
    assert p.read_text() == EXPECTED
