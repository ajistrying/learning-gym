import inspect
from datetime import date, datetime
from typing import Protocol

import pytest

import exercise
import infra

TUESDAY = date(2026, 11, 10)
SATURDAY = date(2026, 11, 14)


def invoices():
    return [
        {"id": "A1", "email": "ada@example.com", "amount": 12000, "due": date(2026, 11, 1)},
        {"id": "A2", "email": "bob@example.com", "amount": 5000, "due": date(2026, 10, 1),
         "last_reminded": date(2026, 11, 5)},                       # reminded 5 days ago
        {"id": "A3", "email": "cy@example.com", "amount": 999, "due": date(2026, 10, 1),
         "last_reminded": date(2026, 11, 2)},                       # reminded 8 days ago
        {"id": "A4", "email": "di@example.com", "amount": 25050, "due": date(2026, 8, 1)},
        {"id": "A5", "email": None, "amount": 100, "due": date(2026, 8, 1)},
        {"id": "A6", "email": "ed@example.com", "amount": 100, "due": date(2026, 8, 1), "disputed": True},
        {"id": "A7", "email": "fi@example.com", "amount": 100, "due": date(2026, 11, 20)},
        {"id": "A8", "email": "gu@example.com", "amount": 100, "due": date(2026, 8, 1), "paid": True},
        {"id": "A9", "email": "hu@example.com", "amount": 100, "due": TUESDAY},
        {"id": "B30", "email": "ix@example.com", "amount": 700, "due": date(2026, 10, 11)},
        {"id": "B60", "email": "jo@example.com", "amount": 700, "due": date(2026, 9, 11)},
    ]


EXPECTED_MAIL = [
    ("ada@example.com", "Reminder: invoice A1",
     "Invoice A1 was due on 2026-11-01 (9 days ago).\nAmount due: 120.00"),
    ("cy@example.com", "Second reminder: invoice A3",
     "Invoice A3 was due on 2026-10-01 (40 days ago).\nA late fee of 5.00 has been added.\nAmount due: 14.99"),
    ("di@example.com", "FINAL NOTICE: invoice A4",
     "Invoice A4 was due on 2026-08-01 (101 days ago).\nA late fee of 15.00 has been added.\nAmount due: 265.50"),
    ("ix@example.com", "Reminder: invoice B30",
     "Invoice B30 was due on 2026-10-11 (30 days ago).\nAmount due: 7.00"),
    ("jo@example.com", "Second reminder: invoice B60",
     "Invoice B60 was due on 2026-09-11 (60 days ago).\nA late fee of 5.00 has been added.\nAmount due: 12.00"),
    ("finance@shop.example", "Reminder run 2026-11-10", "5 reminders sent, 1 final notices"),
]
REMINDED = ["A1", "A3", "A4", "B30", "B60"]


# ---- characterization: the old way, patching globals (passes on the legacy code) ----

@pytest.fixture
def legacy_world(monkeypatch):
    """Everything the legacy code grabs by itself, replaced behind its back."""
    monkeypatch.setattr(infra.Database, "_instance", None)
    for inv in invoices():
        infra.Database.get().add_invoice(inv)
    outbox = []
    monkeypatch.setattr(infra.HttpEmailClient, "send", lambda self, *mail: outbox.append(mail))

    def freeze(day):
        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(day.year, day.month, day.day, 3, 0)
        monkeypatch.setattr(exercise, "datetime", Frozen, raising=False)
    return outbox, freeze


def test_nightly_run_is_unchanged(legacy_world):
    outbox, freeze = legacy_world
    freeze(TUESDAY)
    assert exercise.run_nightly_reminders() == 5
    assert outbox == EXPECTED_MAIL
    stored = {inv["id"]: inv.get("last_reminded") for inv in infra.Database.get().unpaid_invoices()}
    assert [i for i, d in stored.items() if d == TUESDAY] == REMINDED


def test_second_run_same_day_sends_nothing(legacy_world):
    outbox, freeze = legacy_world
    freeze(TUESDAY)
    exercise.run_nightly_reminders()
    outbox.clear()
    assert exercise.run_nightly_reminders() == 0
    assert outbox == []


def test_no_mail_at_weekends(legacy_world):
    outbox, freeze = legacy_world
    freeze(SATURDAY)
    assert exercise.run_nightly_reminders() == 0
    assert outbox == []


# ---- the seams: a plain unit test, no patching ----

class FakeStore:
    def __init__(self, rows):
        self.rows = {r["id"]: dict(r) for r in rows}

    def unpaid_invoices(self):
        return [dict(r) for r in self.rows.values() if not r.get("paid")]

    def mark_reminded(self, invoice_id, when):
        self.rows[invoice_id]["last_reminded"] = when


class FakeMailer:
    def __init__(self):
        self.sent = []

    def send(self, to, subject, body):
        self.sent.append((to, subject, body))


def service(day, rows=None, **kwargs):
    store, mailer = FakeStore(invoices() if rows is None else rows), FakeMailer()
    return exercise.ReminderService(store, mailer, lambda: day, **kwargs), store, mailer


def test_ports_are_protocols():
    assert Protocol in exercise.InvoiceStore.__mro__
    assert Protocol in exercise.Mailer.__mro__


def test_constructor_takes_the_dependencies():
    params = list(inspect.signature(exercise.ReminderService).parameters)
    assert params[:3] == ["invoices", "mailer", "today"]


def test_service_with_fakes():
    svc, store, mailer = service(TUESDAY)
    assert svc.send_reminders() == 5
    assert mailer.sent == EXPECTED_MAIL
    assert [i for i, r in store.rows.items() if r.get("last_reminded") == TUESDAY] == REMINDED


def test_service_with_fakes_at_the_weekend():
    svc, _, mailer = service(SATURDAY)
    assert svc.send_reminders() == 0 and mailer.sent == []


def test_no_finance_summary_when_nothing_was_sent():
    svc, _, mailer = service(TUESDAY, rows=[invoices()[6]])
    assert svc.send_reminders() == 0 and mailer.sent == []


def test_service_reaches_for_nothing_global():
    src = inspect.getsource(exercise.ReminderService)
    for hidden in ["Database", "HttpEmailClient", "datetime.now", "date.today", "os.environ"]:
        assert hidden not in src, f"ReminderService still reaches for {hidden}"


def test_composition_root_wires_the_real_things(monkeypatch):
    monkeypatch.setattr(infra.Database, "_instance", None)
    svc = exercise.build_reminder_service()
    assert svc.invoices is infra.Database.get()
    assert isinstance(svc.mailer, infra.HttpEmailClient)
    assert isinstance(svc.today(), date)


# ---- the pure rule ----

def test_reminder_for_is_pure():
    inv = invoices()[3]
    before = dict(inv)
    r = exercise.reminder_for(inv, TUESDAY)
    assert r == exercise.Reminder(*EXPECTED_MAIL[2])
    assert inv == before
    with pytest.raises(Exception):
        r.subject = "changed"  # a frozen value


@pytest.mark.parametrize("index", [1, 4, 5, 6, 8])
def test_reminder_for_skips(index):
    assert exercise.reminder_for(invoices()[index], TUESDAY) is None


# ---- the new requirement: public holidays ----

def test_no_mail_on_holidays():
    holiday = TUESDAY
    svc, _, mailer = service(holiday, holidays=frozenset({holiday}))
    assert svc.send_reminders() == 0 and mailer.sent == []
    svc, _, mailer = service(date(2026, 11, 11), holidays=frozenset({holiday}))
    assert svc.send_reminders() == 6  # the next day is a normal day (A9 is now late too)


def test_holidays_default_to_none():
    svc, _, _ = service(TUESDAY)
    assert svc.send_reminders() == 5
