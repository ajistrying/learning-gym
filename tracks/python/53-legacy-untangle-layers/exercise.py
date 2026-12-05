"""Legacy: the library's loans-desk command-line tool.

    python library.py borrow 978-0 ada --date 2026-11-02
    python library.py return 978-0

Every function does a bit of everything: business rules print and call sys.exit, validation
re-reads the JSON file, and date parsing (a CLI concern) is called from deep inside the rules.
You can't test a loan rule without a file on disk and a captured stdout.

Untangle it into four layers with one-way dependencies (see lesson.md), then add `renew`.
"""

import json
import os
import sys
from datetime import date, timedelta

DB_PATH = "library.json"
LOAN_DAYS = 14
MAX_LOANS = 3
FINE_PER_DAY = 25  # cents
FINE_LIMIT = 500  # cents; above this a member can't borrow
USAGE = "usage: library borrow ISBN MEMBER [--date YYYY-MM-DD] | library return ISBN [--date YYYY-MM-DD]"


def load():
    if not os.path.exists(DB_PATH):
        return {"books": {}, "members": {}}
    with open(DB_PATH) as f:
        return json.load(f)


def save(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2, sort_keys=True)


def parse_day(text):
    if text is None:
        return date.today()
    try:
        return date.fromisoformat(text)
    except ValueError:
        print("error: bad date %r" % text)
        sys.exit(2)


def check_member(name):
    db = load()
    if name not in db["members"]:
        print("error: unknown member %s" % name)
        sys.exit(1)
    member = db["members"][name]
    if member["fines"] > FINE_LIMIT:
        print("error: %s owes %.2f, pay first" % (name, member["fines"] / 100))
        sys.exit(1)
    loans = [b for b in db["books"].values() if b["borrower"] == name]
    if len(loans) >= MAX_LOANS:
        print("error: %s already has %d books" % (name, MAX_LOANS))
        sys.exit(1)
    return member


def borrow(isbn, name, when):
    day = parse_day(when)
    check_member(name)
    db = load()
    book = db["books"].get(isbn)
    if book is None:
        print("error: no book %s" % isbn)
        sys.exit(1)
    if book["borrower"]:
        print("error: %s is out until %s" % (book["title"], book["due"]))
        sys.exit(1)
    book["borrower"] = name
    book["due"] = (day + timedelta(days=LOAN_DAYS)).isoformat()
    save(db)
    print("%s borrowed %s, due %s" % (name, book["title"], book["due"]))


def give_back(isbn, when):
    day = parse_day(when)
    db = load()
    book = db["books"].get(isbn)
    if book is None or not book["borrower"]:
        print("error: %s is not on loan" % isbn)
        sys.exit(1)
    name = book["borrower"]
    late = (day - date.fromisoformat(book["due"])).days
    if late > 0:
        fine = late * FINE_PER_DAY
        db["members"][name]["fines"] += fine
        print("%s returned %s %d days late, fine %.2f" % (name, book["title"], late, fine / 100))
    else:
        print("%s returned %s" % (name, book["title"]))
    book["borrower"] = None
    book["due"] = None
    save(db)


def main(argv):
    when = None
    if "--date" in argv:
        i = argv.index("--date")
        if i + 1 >= len(argv):
            print(USAGE)
            sys.exit(2)
        when = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) == 3 and argv[0] == "borrow":
        borrow(argv[1], argv[2], when)
    elif len(argv) == 2 and argv[0] == "return":
        give_back(argv[1], when)
    else:
        print(USAGE)
        sys.exit(2)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


# TODO (see lesson.md): domain (LoanError, Library, Loan, Returned, borrow, return_book, renew),
# storage (JsonLibraryStore), service (LibraryStore, LibraryService), cli (main).
