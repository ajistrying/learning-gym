from collections.abc import Callable
from typing import Any


def register_user(users, name, mail_log, audit_log):
    # Knows about every side effect. Each new one = another parameter and another line here.
    users.append(name)
    mail_log.append(f"welcome {name}")
    audit_log.append(f"registered {name}")


# TODO: EventBus and a decoupled register_user(bus, users, name) (see lesson.md)
