"""Fake external systems. They live outside the graph, so they survive a 'crash' of the graph process."""


class ProcessCrash(Exception):
    """Stands in for the worker process dying (OOM kill, deploy, power cut)."""


class FakeNotifier:
    """Sends messages. NOT idempotent: every call is another email in someone's inbox."""

    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def send(self, to: str, text: str) -> None:
        self.sent.append((to, text))


class FakePayments:
    """Like Stripe: a repeated idempotency_key returns the original charge instead of charging again.

    `crash_after_charge=True` makes the first call succeed at the provider and then kill the caller
    before it gets the reply. `on_charge` is called at the start of every request (tests use it to peek).
    """

    def __init__(self, crash_after_charge: bool = False, on_charge=None):
        self.charges: dict[str, tuple[str, int]] = {}  # idempotency_key -> (charge_id, amount)
        self.requests = 0
        self.crash_after_charge = crash_after_charge
        self.on_charge = on_charge

    def charge(self, amount: int, idempotency_key: str) -> str:
        self.requests += 1
        if self.on_charge:
            self.on_charge()
        if idempotency_key not in self.charges:
            self.charges[idempotency_key] = (f"ch_{len(self.charges) + 1}", amount)
        if self.crash_after_charge:
            self.crash_after_charge = False
            raise ProcessCrash("worker died after the provider charged the card")
        return self.charges[idempotency_key][0]
