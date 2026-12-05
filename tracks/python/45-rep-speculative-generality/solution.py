"""Welcome emails for new workspace sign-ups. One channel, one caller, one function."""

WELCOME_SUBJECT = "Welcome, {name}!"
WELCOME_BODY = "Hi {name}, your {plan} workspace is ready."


def send_welcome(user: dict, outbox: list[dict]) -> bool:
    if user.get("unsubscribed"):
        return False
    outbox.append({"to": user["email"], "subject": WELCOME_SUBJECT.format(**user),
                   "body": WELCOME_BODY.format(**user)})
    return True
