from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Sale:
    region: str
    product: str
    amount: float


def parse_sales(csv_text: str) -> list[Sale]:
    sales = []
    for line in csv_text.strip().splitlines()[1:]:
        region, product, amount = line.split(",")
        sales.append(Sale(region, product, float(amount)))
    return sales


def _sum_by(sales: Iterable[Sale], key: str) -> dict[str, float]:
    sums: defaultdict[str, float] = defaultdict(float)
    for s in sales:
        sums[getattr(s, key)] += s.amount
    return dict(sums)


def total(sales: Iterable[Sale]) -> float:
    return sum(s.amount for s in sales)


def by_region(sales: Iterable[Sale]) -> dict[str, float]:
    return dict(sorted(_sum_by(sales, "region").items()))


def top_product(sales: Iterable[Sale]) -> str:
    return min(_sum_by(sales, "product").items(), key=lambda kv: (-kv[1], kv[0]))[0]


def render_report(sales: list[Sale]) -> str:
    lines = [f"Total: {total(sales):.2f}", "By region:"]
    lines += [f"  {region}: {amount:.2f}" for region, amount in by_region(sales).items()]
    lines.append(f"Top product: {top_product(sales)}")
    return "\n".join(lines) + "\n"


def save_report(text: str, path: str | Path) -> None:
    Path(path).write_text(text)
