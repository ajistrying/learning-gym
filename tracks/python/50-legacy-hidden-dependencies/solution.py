"""The nightly payment-reminder job, with its dependencies passed in instead of grabbed."""

import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from infra import Database, HttpEmailClient

FINANCE = "finance@shop.example"
REMIND_EVERY_DAYS = 7
# (more than N days late, subject prefix, late fee in cents), most severe first
STAGES = ((60, "FINAL NOTICE", 1500), (30, "Second reminder", 500), (0, "Reminder", 0))


class InvoiceStore(Protocol):
    def unpaid_invoices(self) -> list[dict]: ...
    def mark_reminded(self, invoice_id: str, when: date) -> None: ...


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


@dataclass(frozen=True)
class Reminder:
    to: str
    subject: str
    body: str


def _money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def _due_for_reminder(invoice: dict, today: date) -> bool:
    if not invoice.get("email") or invoice.get("disputed") or invoice["due"] >= today:
        return False
    last = invoice.get("last_reminded")
    return last is None or (today - last).days >= REMIND_EVERY_DAYS


def reminder_for(invoice: dict, today: date) -> Reminder | None:
    """Pure: which reminder (if any) this invoice gets today."""
    if not _due_for_reminder(invoice, today):
        return None
    days_late = (today - invoice["due"]).days
    prefix, fee = next((p, f) for limit, p, f in STAGES if days_late > limit)
    body = f"Invoice {invoice['id']} was due on {invoice['due'].isoformat()} ({days_late} days ago).\n"
    if fee:
        body += f"A late fee of {_money(fee)} has been added.\n"
    body += f"Amount due: {_money(invoice['amount'] + fee)}"
    return Reminder(invoice["email"], f"{prefix}: invoice {invoice['id']}", body)


class ReminderService:
    def __init__(self, invoices: InvoiceStore, mailer: Mailer, today: Callable[[], date],
                 holidays: frozenset[date] = frozenset()) -> None:
        self.invoices = invoices
        self.mailer = mailer
        self.today = today
        self.holidays = holidays

    def send_reminders(self) -> int:
        today = self.today()
        if today.weekday() >= 5 or today in self.holidays:
            return 0
        sent = finals = 0
        for invoice in self.invoices.unpaid_invoices():
            reminder = reminder_for(invoice, today)
            if reminder is None:
                continue
            self.mailer.send(reminder.to, reminder.subject, reminder.body)
            self.invoices.mark_reminded(invoice["id"], today)
            sent += 1
            finals += reminder.subject.startswith("FINAL")
        if sent:
            self.mailer.send(FINANCE, f"Reminder run {today.isoformat()}",
                             f"{sent} reminders sent, {finals} final notices")
        return sent


def build_reminder_service() -> ReminderService:
    """Composition root: the only place that knows about the real infrastructure."""
    return ReminderService(Database.get(), HttpEmailClient(os.environ.get("MAIL_API_KEY", "dev-key")),
                           lambda: datetime.now().date())


def run_nightly_reminders() -> int:
    return build_reminder_service().send_reminders()
