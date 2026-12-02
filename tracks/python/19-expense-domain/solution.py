"""Domain core of the expense tracker: no I/O, no CLI, only rules."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Expense:
    id: int
    amount: int  # cents
    category: str
    spent_on: date
    description: str = ""

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError(f"amount must be positive, got {self.amount}")
        if not self.category.strip():
            raise ValueError("category must not be blank")
        object.__setattr__(self, "category", self.category.strip().lower())
        object.__setattr__(self, "description", self.description.strip())


def parse_amount(text: str) -> int:
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}") from None
    if not value.is_finite() or value <= 0:
        raise ValueError(f"amount must be positive: {text!r}")
    cents = value * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"at most 2 decimals: {text!r}")
    return int(cents)


def format_amount(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def parse_month(text: str) -> tuple[int, int]:
    try:
        year, month = (int(part) for part in text.split("-"))
    except ValueError:
        raise ValueError(f"month must look like YYYY-MM: {text!r}") from None
    if not 1 <= month <= 12:
        raise ValueError(f"month must be 1..12: {text!r}")
    return year, month


def total(expenses: Iterable[Expense]) -> int:
    return sum(e.amount for e in expenses)


def by_category(expenses: Iterable[Expense]) -> dict[str, int]:
    sums: defaultdict[str, int] = defaultdict(int)
    for e in expenses:
        sums[e.category] += e.amount
    return dict(sorted(sums.items()))


def in_month(expenses: Iterable[Expense], year: int, month: int) -> list[Expense]:
    return [e for e in expenses if (e.spent_on.year, e.spent_on.month) == (year, month)]
