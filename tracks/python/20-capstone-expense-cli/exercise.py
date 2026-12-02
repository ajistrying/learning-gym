import argparse
import json
from collections.abc import Callable, Sequence
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Protocol

from domain import (Expense, by_category, format_amount, in_month, parse_amount, parse_month,
                    total)

# TODO: ExpenseRepository, InMemoryExpenseRepository, JsonExpenseRepository (see lesson.md)


def main(argv: Sequence[str] | None = None, *, repo=None,
         today: Callable[[], date] = date.today) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
