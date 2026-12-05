from dataclasses import replace
from datetime import date, datetime, timedelta
from unittest.mock import create_autospec

import pytest

from impl import Invoice, Notifier, ReminderService

NOW = datetime(2026, 3, 10, 9, 0)
OVERDUE = date(2026, 3, 1)


class FakeRepo:
    """In-memory InvoiceRepo. Hands out copies, like a real database would."""

    def __init__(self, *invoices: Invoice):
        self.rows = {inv.id: inv for inv in invoices}

    def all(self) -> list[Invoice]:
        return [replace(inv) for inv in self.rows.values()]

    def save(self, invoice: Invoice) -> None:
        self.rows[invoice.id] = replace(invoice)


@pytest.fixture
def notifier():
    return create_autospec(Notifier, instance=True)


def run(repo, notifier):
    return ReminderService(repo, notifier, clock=lambda: NOW).send_reminders()


def invoice(id="INV-1", email="a@example.com", **kw):
    return Invoice(id, email, kw.pop("amount_cents", 1250), kw.pop("due", OVERDUE), **kw)


def test_overdue_invoice_gets_one_reminder_and_is_stamped(notifier):
    repo = FakeRepo(invoice())
    assert run(repo, notifier) == 1
    notifier.send.assert_called_once_with("a@example.com", "Invoice INV-1 for $12.50 is overdue")
    assert repo.rows["INV-1"].last_reminded == NOW


@pytest.mark.parametrize("inv", [
    invoice(paid=True),
    invoice(due=NOW.date()),
    invoice(due=NOW.date() + timedelta(days=1)),
], ids=["paid", "due-today", "not-yet-due"])
def test_not_overdue_invoices_are_skipped(notifier, inv):
    repo = FakeRepo(inv)
    assert run(repo, notifier) == 0
    notifier.send.assert_not_called()
    assert repo.rows["INV-1"].last_reminded is None


@pytest.mark.parametrize(("ago", "expected"), [
    (timedelta(days=7), 1),
    (timedelta(days=7) - timedelta(seconds=1), 0),
])
def test_cooldown_boundary(notifier, ago, expected):
    repo = FakeRepo(invoice(last_reminded=NOW - ago))
    assert run(repo, notifier) == expected
    assert notifier.send.call_count == expected


def test_running_twice_reminds_once(notifier):
    repo = FakeRepo(invoice())
    run(repo, notifier)
    assert run(repo, notifier) == 0
    assert notifier.send.call_count == 1


def test_failed_send_is_not_stamped_and_others_still_go_out(notifier):
    def send(to, message):
        if to == "bad@example.com":
            raise ConnectionError("smtp down")

    notifier.send.side_effect = send
    repo = FakeRepo(invoice("INV-1", "bad@example.com"), invoice("INV-2", "ok@example.com"))
    assert run(repo, notifier) == 1
    assert repo.rows["INV-1"].last_reminded is None
    assert repo.rows["INV-2"].last_reminded == NOW
