"""The loans-desk tool in four layers: domain <- service <- cli, and storage -> domain.

Dependencies point one way. The domain knows nothing else. Storage and the service know the
domain. Only the CLI knows everything, and it is the one place that wires them together.
"""

import json
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Protocol

# =============================== domain ===============================
LOAN_DAYS = 14
MAX_LOANS = 3
FINE_PER_DAY = 25  # cents
FINE_LIMIT = 500  # cents; above this a member can't borrow


class LoanError(Exception):
    """A loan rule was broken. The message is meant for the person at the desk."""


@dataclass
class Book:
    title: str
    borrower: str | None = None
    due: date | None = None


@dataclass
class Library:
    books: dict[str, Book] = field(default_factory=dict)
    members: dict[str, int] = field(default_factory=dict)  # member -> unpaid fines (cents)


@dataclass(frozen=True)
class Loan:
    member: str
    title: str
    due: date


@dataclass(frozen=True)
class Returned:
    member: str
    title: str
    days_late: int
    fine: int  # cents


def _check_member_may_borrow(library: Library, member: str) -> None:
    if member not in library.members:
        raise LoanError(f"unknown member {member}")
    if library.members[member] > FINE_LIMIT:
        raise LoanError(f"{member} owes {library.members[member] / 100:.2f}, pay first")
    if sum(book.borrower == member for book in library.books.values()) >= MAX_LOANS:
        raise LoanError(f"{member} already has {MAX_LOANS} books")


def _on_loan(library: Library, isbn: str) -> Book:
    book = library.books.get(isbn)
    if book is None or not book.borrower or book.due is None:
        raise LoanError(f"{isbn} is not on loan")
    return book


def borrow(library: Library, isbn: str, member: str, today: date) -> Loan:
    _check_member_may_borrow(library, member)
    book = library.books.get(isbn)
    if book is None:
        raise LoanError(f"no book {isbn}")
    if book.borrower:
        raise LoanError(f"{book.title} is out until {book.due}")
    book.borrower, book.due = member, today + timedelta(days=LOAN_DAYS)
    return Loan(member, book.title, book.due)


def return_book(library: Library, isbn: str, today: date) -> Returned:
    book = _on_loan(library, isbn)
    member, late = book.borrower, max(0, (today - book.due).days)
    if late:
        library.members[member] += late * FINE_PER_DAY
    book.borrower, book.due = None, None
    return Returned(member, book.title, late, late * FINE_PER_DAY)


def renew(library: Library, isbn: str, today: date) -> Loan:
    book = _on_loan(library, isbn)
    if today > book.due:
        raise LoanError(f"{book.title} is overdue since {book.due}, return it first")
    book.due = today + timedelta(days=LOAN_DAYS)
    return Loan(book.borrower, book.title, book.due)


# =============================== storage ==============================
class JsonLibraryStore:
    """Same file format as the legacy tool, so existing library.json files keep working."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> Library:
        if not self.path.exists():
            return Library()
        raw = json.loads(self.path.read_text())
        books = {isbn: Book(b["title"], b["borrower"], b["due"] and date.fromisoformat(b["due"]))
                 for isbn, b in raw["books"].items()}
        return Library(books, {name: m["fines"] for name, m in raw["members"].items()})

    def save(self, library: Library) -> None:
        raw = {
            "books": {isbn: {"title": b.title, "borrower": b.borrower, "due": b.due and b.due.isoformat()}
                      for isbn, b in library.books.items()},
            "members": {name: {"fines": fines} for name, fines in library.members.items()},
        }
        self.path.write_text(json.dumps(raw, indent=2, sort_keys=True))


# =============================== service ==============================
class LibraryStore(Protocol):
    def load(self) -> Library: ...
    def save(self, library: Library) -> None: ...


class LibraryService:
    """Use cases: load, apply one domain operation, save. Saves only when the rule passed."""

    def __init__(self, store: LibraryStore) -> None:
        self.store = store

    def _apply(self, operation, *args):
        library = self.store.load()
        result = operation(library, *args)
        self.store.save(library)
        return result

    def borrow(self, isbn: str, member: str, today: date) -> Loan:
        return self._apply(borrow, isbn, member, today)

    def return_book(self, isbn: str, today: date) -> Returned:
        return self._apply(return_book, isbn, today)

    def renew(self, isbn: str, today: date) -> Loan:
        return self._apply(renew, isbn, today)


# ================================ cli =================================
DB_PATH = "library.json"
USAGE = ("usage: library borrow ISBN MEMBER [--date YYYY-MM-DD] | library return ISBN [--date YYYY-MM-DD]"
         " | library renew ISBN [--date YYYY-MM-DD]")
COMMAND_ARGS = {"borrow": 2, "return": 1, "renew": 1}


def _split_date(argv: list[str]) -> tuple[list[str], str | None] | None:
    if "--date" not in argv:
        return argv, None
    i = argv.index("--date")
    return None if i + 1 >= len(argv) else (argv[:i] + argv[i + 2:], argv[i + 1])


def _run(service: LibraryService, command: str, args: list[str], today: date) -> str:
    if command == "borrow":
        loan = service.borrow(args[0], args[1], today)
        return f"{loan.member} borrowed {loan.title}, due {loan.due}"
    if command == "renew":
        loan = service.renew(args[0], today)
        return f"{loan.member} renewed {loan.title}, due {loan.due}"
    r = service.return_book(args[0], today)
    if r.days_late:
        return f"{r.member} returned {r.title} {r.days_late} days late, fine {r.fine / 100:.2f}"
    return f"{r.member} returned {r.title}"


def main(argv: list[str], store: LibraryStore | None = None) -> int:
    split = _split_date(argv)
    if split is None or not split[0] or COMMAND_ARGS.get(split[0][0]) != len(split[0]) - 1:
        print(USAGE)
        return 2
    (command, *args), when = split
    try:
        today = date.fromisoformat(when) if when is not None else date.today()
    except ValueError:
        print(f"error: bad date {when!r}")
        return 2
    try:
        print(_run(LibraryService(store or JsonLibraryStore(DB_PATH)), command, args, today))
    except LoanError as e:
        print(f"error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
