from collections.abc import Callable
from datetime import datetime
from typing import Protocol


class SmtpMailer:
    def send(self, to: str, subject: str, body: str) -> None:
        raise RuntimeError("would talk to a real SMTP server")


class SignupService:
    def __init__(self):
        self.mailer = SmtpMailer()  # hard-wired: untestable
        self.users = {}

    def signup(self, email):
        email = email.strip().lower()
        if "@" not in email or email in self.users:
            raise ValueError(email)
        self.users[email] = datetime.now()  # hidden dependency on the clock
        self.mailer.send(email, "Welcome", f"Welcome {email}, you joined on {self.users[email]:%Y-%m-%d}.")
        return self.users[email]
