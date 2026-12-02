import exercise
from exercise import EmailChannel, Notifier, SMSChannel, signed, upper


def test_channels():
    assert EmailChannel().deliver("a@x", "hello") == "email:a@x:hello"
    assert SMSChannel().deliver("+31", "x" * 30) == "sms:+31:" + "x" * 20


def test_formatters_are_plain_functions():
    assert upper("hi") == "HI"
    assert signed("Ann")("hi") == "hi -- Ann"


def test_compose_any_combination():
    n = Notifier(SMSChannel(), [signed("Ann"), upper])
    assert n.send("+31", "hi") == "sms:+31:HI -- ANN"
    e = Notifier(EmailChannel(), [upper, signed("Bob")])
    assert e.send("b@x", "yo") == "email:b@x:YO -- Bob"
    assert Notifier(EmailChannel()).send("c@x", "plain") == "email:c@x:plain"


def test_sent_log_per_instance():
    a, b = Notifier(EmailChannel()), Notifier(EmailChannel())
    a.send("x", "1")
    assert a.sent == ["email:x:1"] and b.sent == []


def test_no_inheritance_tree_left():
    assert Notifier.__subclasses__() == []
    for old in ["EmailNotifier", "SMSNotifier", "UppercaseEmailNotifier", "SignedEmailNotifier"]:
        assert not hasattr(exercise, old), f"{old} should be gone"
