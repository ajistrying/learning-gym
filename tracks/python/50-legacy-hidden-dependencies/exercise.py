"""Legacy: the nightly payment-reminder job. A cron job calls run_nightly_reminders().

It works, but you can't unit test it: it grabs the database singleton, reads the wall clock and
builds a network client inside the method. The characterization tests only manage to pin its
behaviour by monkeypatching three globals. Make the dependencies explicit (see lesson.md) so a
plain test with fakes can drive it, then add the holiday rule.
"""

import os
from datetime import date, datetime

from infra import Database, HttpEmailClient

FINANCE = "finance@shop.example"


class ReminderService:
    def send_reminders(self):
        today = datetime.now().date()
        if today.weekday() >= 5:  # nobody reads dunning mail at the weekend
            return 0
        db = Database.get()
        client = HttpEmailClient(os.environ.get("MAIL_API_KEY", "dev-key"))
        sent = 0
        finals = 0
        for inv in db.unpaid_invoices():
            if not inv.get("email"):
                continue
            if inv.get("disputed"):
                continue
            days_late = (today - inv["due"]).days
            if days_late <= 0:
                continue
            last = inv.get("last_reminded")
            if last is not None:
                if (today - last).days < 7:
                    continue
            if days_late > 60:
                subject = "FINAL NOTICE: invoice " + inv["id"]
                fee = 1500
                finals += 1
            else:
                if days_late > 30:
                    subject = "Second reminder: invoice " + inv["id"]
                    fee = 500
                else:
                    subject = "Reminder: invoice " + inv["id"]
                    fee = 0
            total = inv["amount"] + fee
            body = "Invoice %s was due on %s (%d days ago).\n" % (inv["id"], inv["due"].isoformat(), days_late)
            if fee:
                body += "A late fee of %d.%02d has been added.\n" % (fee // 100, fee % 100)
            body += "Amount due: %d.%02d" % (total // 100, total % 100)
            client.send(inv["email"], subject, body)
            db.mark_reminded(inv["id"], today)
            sent += 1
        if sent:
            client.send(FINANCE, "Reminder run " + today.isoformat(),
                        "%d reminders sent, %d final notices" % (sent, finals))
        return sent


def run_nightly_reminders():
    """Entry point the cron job calls. Must keep working with the real infrastructure."""
    return ReminderService().send_reminders()


# TODO (see lesson.md): InvoiceStore and Mailer protocols, a Reminder value, a pure
# reminder_for(invoice, today), ReminderService(invoices, mailer, today, holidays=...),
# build_reminder_service() as the composition root.
