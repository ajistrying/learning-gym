"""Write tests for impl.ReminderService (read impl.py; the send_reminders docstring is the spec).

Pick the right double for each collaborator:
- InvoiceRepo -> a hand-written FAKE (in-memory, behaves like a tiny database). Assert on its state.
- Notifier -> a MOCK (unittest.mock), because the interaction IS the behaviour: was send called,
  how many times, with which arguments.
- clock -> a plain lambda returning a fixed datetime.

Behaviours to cover: which invoices get reminded, the 7-day cooldown (both sides of it), the exact
send call, what is stored afterwards, running twice, and a notifier that fails for one customer.

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
from dataclasses import replace
from datetime import date, datetime, timedelta
from unittest.mock import create_autospec

import pytest

from impl import Invoice, Notifier, ReminderService

NOW = datetime(2026, 3, 10, 9, 0)


class FakeRepo:
    """In-memory InvoiceRepo. Hands out copies, like a real database would."""

    def __init__(self, *invoices: Invoice):
        self.rows = {inv.id: inv for inv in invoices}

    def all(self) -> list[Invoice]:
        return [replace(inv) for inv in self.rows.values()]

    def save(self, invoice: Invoice) -> None:
        raise NotImplementedError  # TODO: store a copy


def test_nothing_overdue_sends_nothing():
    repo = FakeRepo(Invoice("INV-1", "a@example.com", 1250, due=date(2026, 3, 20)))
    notifier = create_autospec(Notifier, instance=True)
    assert ReminderService(repo, notifier, clock=lambda: NOW).send_reminders() == 0
    notifier.send.assert_not_called()


# TODO: more tests. A fixture or small helper that builds the service will save typing.
