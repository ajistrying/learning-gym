"""Production infrastructure the legacy service reaches for. Read it, don't edit it.

In production `Database` talks to Postgres and `HttpEmailClient` calls a mail API. Here the
database is in memory and the mail client refuses to run, which is exactly what you would hit
if you tried to unit test the legacy service on your laptop.
"""

from datetime import date


class Database:
    """A process-wide singleton: everyone who calls Database.get() shares the same instance."""

    _instance: "Database | None" = None

    @classmethod
    def get(cls) -> "Database":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self) -> None:
        self._invoices: dict[str, dict] = {}

    def add_invoice(self, invoice: dict) -> None:
        self._invoices[invoice["id"]] = dict(invoice)

    def unpaid_invoices(self) -> list[dict]:
        """Copies of every unpaid invoice, in insertion order."""
        return [dict(inv) for inv in self._invoices.values() if not inv.get("paid")]

    def mark_reminded(self, invoice_id: str, when: date) -> None:
        self._invoices[invoice_id]["last_reminded"] = when


class HttpEmailClient:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def send(self, to: str, subject: str, body: str) -> None:
        raise ConnectionError(f"refusing to call the real mail API from here (to={to!r})")
