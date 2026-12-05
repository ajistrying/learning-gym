"""Sales report for the ops dashboard.

The nightly export arrives as CSV text (order_id,region,amount_cents,status). The dashboard shows the
headline numbers and a paginated table of orders. Pages are numbered from 1.
"""
import csv
import io
from collections.abc import Iterable, Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    order_id: str
    region: str
    amount_cents: int


def parse_orders(csv_text: str) -> Iterator[Order]:
    """Yield completed orders; cancelled ones are skipped. Streams, so big exports stay cheap."""
    for row in csv.DictReader(io.StringIO(csv_text)):
        if row["status"].strip() == "cancelled":
            continue
        yield Order(row["order_id"].strip(), row["region"].strip(), int(row["amount_cents"]))


class SalesReport:
    def __init__(self, orders: Iterable[Order], page_size: int = 20) -> None:
        if page_size < 1:
            raise ValueError("page_size must be >= 1")
        self._orders = list(orders)  # read many times below; a generator would be empty after the first pass
        self.page_size = page_size

    def order_count(self) -> int:
        return sum(1 for _ in self._orders)

    def total_cents(self) -> int:
        return sum(order.amount_cents for order in self._orders)

    def by_region(self) -> dict[str, int]:
        """Revenue per region, largest first."""
        totals: dict[str, int] = {}
        for order in self._orders:
            totals[order.region] = totals.get(order.region, 0) + order.amount_cents
        return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))

    def page_count(self) -> int:
        return -(-self.order_count() // self.page_size)  # ceiling: a partial last page is still a page

    def page(self, number: int) -> list[Order]:
        """Orders on page `number` (1-based). Pages past the end are empty."""
        if number < 1:
            raise ValueError("pages are numbered from 1")
        start = (number - 1) * self.page_size
        return list(self._orders)[start : start + self.page_size]

    def summary(self) -> dict:
        return {
            "orders": self.order_count(),
            "total_cents": self.total_cents(),
            "by_region": self.by_region(),
            "pages": self.page_count(),
        }


def build_report(csv_text: str, page_size: int = 20) -> SalesReport:
    return SalesReport(parse_orders(csv_text), page_size)
