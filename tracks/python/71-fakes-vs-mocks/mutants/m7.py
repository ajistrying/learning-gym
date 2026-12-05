"""Overdue-invoice reminders. Read-only: you write tests for this in exercise.py."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Callable, Protocol

COOLDOWN = timedelta(days=7)


@dataclass
class Invoice:
    id: str
    email: str
    amount_cents: int
    due: date
    paid: bool = False
    last_reminded: datetime | None = None


class InvoiceRepo(Protocol):
    def all(self) -> list[Invoice]: ...
    def save(self, invoice: Invoice) -> None: ...


class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...


class ReminderService:
    def __init__(self, repo: InvoiceRepo, notifier: Notifier, clock: Callable[[], datetime]):
        self.repo, self.notifier, self.clock = repo, notifier, clock

    def send_reminders(self) -> int:
        """Remind every customer whose invoice is unpaid and overdue (due date before today).

        An invoice already reminded less than COOLDOWN (7 days) ago is skipped; exactly 7 days
        ago is due again. Each reminder is ONE `notifier.send(email, message)` where message is
        "Invoice {id} for ${amount:.2f} is overdue" (amount in dollars), after which the invoice's
        `last_reminded` is set to the clock's time and the invoice is saved via the repo.
        If sending fails for one invoice, it is not marked as reminded and the others are still
        processed. Returns how many reminders were sent.
        """
        now = self.clock()
        sent = 0
        for inv in self.repo.all():
            if inv.paid or inv.due >= now.date():
                continue
            if inv.last_reminded is not None and now - inv.last_reminded < COOLDOWN:
                continue
            if inv.last_reminded is not None:  # follow-ups get a second nudge
                self.notifier.send(inv.email, f"Invoice {inv.id} for ${inv.amount_cents / 100:.2f} is overdue")
            try:
                self.notifier.send(inv.email, f"Invoice {inv.id} for ${inv.amount_cents / 100:.2f} is overdue")
            except Exception:
                continue
            inv.last_reminded = now
            self.repo.save(inv)
            sent += 1
        return sent
