import inspect

import exercise

ADA = {"name": "Ada", "email": "ada@example.com", "plan": "Pro"}

# ---- characterization: the email must not change ----

def test_welcome_email_lands_in_the_outbox():
    outbox = []
    exercise.send_welcome(ADA, outbox)
    assert outbox == [{"to": "ada@example.com", "subject": "Welcome, Ada!",
                       "body": "Hi Ada, your Pro workspace is ready."}]


def test_appends_without_touching_earlier_messages():
    outbox = [{"to": "x", "subject": "y", "body": "z"}]
    exercise.send_welcome(ADA, outbox)
    exercise.send_welcome(ADA | {"name": "Grace", "email": "grace@example.com"}, outbox)
    assert [m["to"] for m in outbox] == ["x", "ada@example.com", "grace@example.com"]


# ---- structure: the speculative layers are gone ----

def test_no_classes_left():
    classes = [n for n, c in inspect.getmembers(exercise, inspect.isclass) if c.__module__ == exercise.__name__]
    assert not classes, f"abstractions with a single implementation and a single caller: {classes}"


def test_abc_is_not_imported():
    assert "ABC" not in vars(exercise) and "abstractmethod" not in vars(exercise)


def test_send_welcome_has_only_the_parameters_anyone_uses():
    assert list(inspect.signature(exercise.send_welcome).parameters) == ["user", "outbox"]


def test_send_welcome_is_short():
    lines = [line for line in inspect.getsource(exercise.send_welcome).splitlines() if line.strip()]
    assert len(lines) <= 8, f"send_welcome is {len(lines)} non-blank lines; at most 8"


# ---- new requirement: unsubscribed users get nothing ----

def test_unsubscribed_users_are_skipped():
    outbox = []
    assert exercise.send_welcome(ADA | {"unsubscribed": True}, outbox) is False
    assert outbox == []


def test_returns_true_when_sent():
    assert exercise.send_welcome(ADA | {"unsubscribed": False}, []) is True
