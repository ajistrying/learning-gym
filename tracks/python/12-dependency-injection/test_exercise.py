from datetime import datetime
from typing import Protocol

import pytest

from exercise import Mailer, SignupService

NOW = datetime(2026, 3, 14, 9, 30)


class FakeMailer:
    def __init__(self, fail=False):
        self.sent = []
        self.fail = fail

    def send(self, to, subject, body):
        if self.fail:
            raise ConnectionError("smtp down")
        self.sent.append((to, subject, body))


def test_mailer_is_a_protocol():
    assert Protocol in Mailer.__mro__


def test_signup_with_injected_fakes():
    mailer = FakeMailer()
    svc = SignupService(mailer, clock=lambda: NOW)
    assert svc.signup("  Ann@Example.com ") == NOW
    assert svc.users == {"ann@example.com": NOW}
    assert mailer.sent == [("ann@example.com", "Welcome",
                            "Welcome ann@example.com, you joined on 2026-03-14.")]


def test_rejects_bad_and_duplicate():
    svc = SignupService(FakeMailer(), clock=lambda: NOW)
    with pytest.raises(ValueError):
        svc.signup("no-at-sign")
    svc.signup("a@b.c")
    with pytest.raises(ValueError):
        svc.signup("A@B.C")
    assert len(svc.mailer.sent) == 1


def test_mail_failure_rolls_back():
    svc = SignupService(FakeMailer(fail=True), clock=lambda: NOW)
    with pytest.raises(ConnectionError):
        svc.signup("a@b.c")
    assert svc.users == {}


def test_default_clock_is_real_time():
    before = datetime.now()
    joined = SignupService(FakeMailer()).signup("x@y.z")
    assert before <= joined <= datetime.now()
