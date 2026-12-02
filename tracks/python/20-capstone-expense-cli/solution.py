import argparse
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Protocol

from domain import (Expense, by_category, format_amount, in_month, parse_amount, parse_month,
                    total)


class ExpenseRepository(Protocol):
    def add(self, expense: Expense) -> None: ...
    def all(self) -> list[Expense]: ...
    def next_id(self) -> int: ...


class InMemoryExpenseRepository:
    def __init__(self) -> None:
        self._items: list[Expense] = []

    def add(self, expense: Expense) -> None:
        self._items.append(expense)

    def all(self) -> list[Expense]:
        return list(self._items)

    def next_id(self) -> int:
        return max((e.id for e in self._items), default=0) + 1


class JsonExpenseRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def all(self) -> list[Expense]:
        if not self.path.exists():
            return []
        rows = json.loads(self.path.read_text())
        return [Expense(**{**r, "spent_on": date.fromisoformat(r["spent_on"])}) for r in rows]

    def add(self, expense: Expense) -> None:
        rows = [asdict(e) for e in [*self.all(), expense]]
        self.path.write_text(json.dumps(rows, indent=2, default=date.isoformat))

    def next_id(self) -> int:
        return max((e.id for e in self.all()), default=0) + 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="expenses", description="Track your spending.")
    parser.add_argument("--db", default="expenses.json", help="JSON file to store expenses in")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record an expense")
    add.add_argument("amount")
    add.add_argument("category")
    add.add_argument("description", nargs="?", default="")
    add.add_argument("--date", dest="spent_on", help="YYYY-MM-DD (default: today)")

    lst = sub.add_parser("list", help="list expenses")
    lst.add_argument("--category")

    summary = sub.add_parser("summary", help="totals per category")
    summary.add_argument("--month", help="YYYY-MM")
    return parser


def cmd_add(args: argparse.Namespace, repo: ExpenseRepository, today: Callable[[], date]) -> None:
    spent_on = date.fromisoformat(args.spent_on) if args.spent_on else today()
    e = Expense(repo.next_id(), parse_amount(args.amount), args.category, spent_on, args.description)
    repo.add(e)
    suffix = f" ({e.description})" if e.description else ""
    print(f"Added #{e.id}: {format_amount(e.amount)} {e.category}{suffix}")


def cmd_list(args: argparse.Namespace, repo: ExpenseRepository) -> None:
    expenses = sorted(repo.all(), key=lambda e: e.id)
    if args.category:
        expenses = [e for e in expenses if e.category == args.category.strip().lower()]
    if not expenses:
        print("No expenses.")
    for e in expenses:
        print(f"#{e.id} {e.spent_on} {e.category} {format_amount(e.amount)} {e.description}".rstrip())


def cmd_summary(args: argparse.Namespace, repo: ExpenseRepository) -> None:
    expenses = repo.all()
    if args.month:
        expenses = in_month(expenses, *parse_month(args.month))
    if not expenses:
        print("No expenses.")
        return
    for category, cents in by_category(expenses).items():
        print(f"{category}: {format_amount(cents)}")
    print(f"total: {format_amount(total(expenses))}")


def main(argv: Sequence[str] | None = None, *, repo: ExpenseRepository | None = None,
         today: Callable[[], date] = date.today) -> int:
    args = build_parser().parse_args(argv)
    repo = repo if repo is not None else JsonExpenseRepository(args.db)
    try:
        match args.command:
            case "add":
                cmd_add(args, repo, today)
            case "list":
                cmd_list(args, repo)
            case "summary":
                cmd_summary(args, repo)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
