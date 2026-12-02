from collections.abc import Callable
from datetime import datetime
from typing import Protocol


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class SmtpMailer:
    def send(self, to: str, subject: str, body: str) -> None:
        raise RuntimeError("would talk to a real SMTP server")


class SignupService:
    def __init__(self, mailer: Mailer, clock: Callable[[], datetime] = datetime.now) -> None:
        self.mailer = mailer
        self.clock = clock
        self.users: dict[str, datetime] = {}

    def signup(self, email: str) -> datetime:
        email = email.strip().lower()
        if "@" not in email:
            raise ValueError(f"invalid email: {email!r}")
        if email in self.users:
            raise ValueError(f"already registered: {email}")
        joined = self.clock()
        self.users[email] = joined
        try:
            self.mailer.send(email, "Welcome", f"Welcome {email}, you joined on {joined:%Y-%m-%d}.")
        except Exception:
            del self.users[email]
            raise
        return joined
