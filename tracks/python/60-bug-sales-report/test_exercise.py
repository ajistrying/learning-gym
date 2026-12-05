import inspect

import pytest

from exercise import Order, SalesReport, build_report, parse_orders

EXPORT = """order_id,region,amount_cents,status
A1,eu,1000,completed
A2,us,2500,completed
A3,eu,500,cancelled
A4,apac,700,completed
A5,us,300,completed
A6,eu,1200,completed
"""

ORDERS = [
    Order("A1", "eu", 1000),
    Order("A2", "us", 2500),
    Order("A4", "apac", 700),
    Order("A5", "us", 300),
    Order("A6", "eu", 1200),
]


def test_parse_skips_cancelled_orders():
    # passes before the fix too: keep it passing
    assert list(parse_orders(EXPORT)) == ORDERS


def test_headline_numbers_from_a_list():
    # passes before the fix too
    report = SalesReport(ORDERS)
    assert report.total_cents() == 5700
    assert report.by_region() == {"us": 2800, "eu": 2200, "apac": 700}
    assert list(report.by_region()) == ["us", "eu", "apac"]


def test_summary_from_the_csv_export():
    report = build_report(EXPORT, page_size=2)
    assert report.summary() == {
        "orders": 5,
        "total_cents": 5700,
        "by_region": {"us": 2800, "eu": 2200, "apac": 700},
        "pages": 3,
    }


def test_numbers_are_stable_across_repeated_calls():
    report = build_report(EXPORT)
    assert report.total_cents() == 5700
    assert report.total_cents() == 5700          # the dashboard refreshes every minute
    assert report.order_count() == 5


@pytest.mark.parametrize("orders", [ORDERS, iter(ORDERS)], ids=["list", "iterator"])
def test_pages_are_one_based_and_cover_every_order(orders):
    report = SalesReport(orders, page_size=2)
    assert report.page_count() == 3
    assert [o.order_id for o in report.page(1)] == ["A1", "A2"]
    assert [o.order_id for o in report.page(2)] == ["A4", "A5"]
    assert [o.order_id for o in report.page(3)] == ["A6"]
    assert report.page(4) == []


def test_exact_multiple_of_page_size():
    report = SalesReport(ORDERS[:4], page_size=2)
    assert report.page_count() == 2
    assert SalesReport([], page_size=2).page_count() == 0
    with pytest.raises(ValueError):
        report.page(0)


def test_public_api_unchanged():
    assert list(inspect.signature(SalesReport.__init__).parameters) == ["self", "orders", "page_size"]
    assert inspect.isgeneratorfunction(parse_orders)   # it stays a streaming parser
