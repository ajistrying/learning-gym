import inspect

from exercise import EventBus, register_user


def test_publish_in_order_and_count():
    bus, got = EventBus(), []
    bus.subscribe("e", lambda p: got.append(("a", p)))
    bus.subscribe("e", lambda p: got.append(("b", p)))
    assert bus.publish("e", 1) == 2
    assert got == [("a", 1), ("b", 1)]
    assert bus.publish("nobody-listens") == 0


def test_unsubscribe():
    bus, got = EventBus(), []
    unsub = bus.subscribe("e", got.append)
    bus.publish("e", 1)
    unsub()
    unsub()
    bus.publish("e", 2)
    assert got == [1]


def test_handler_may_unsubscribe_during_publish():
    bus, got = EventBus(), []
    unsubs = []

    def once(p):
        got.append(("once", p))
        unsubs[0]()
    unsubs.append(bus.subscribe("e", once))
    bus.subscribe("e", lambda p: got.append(("always", p)))
    bus.publish("e", 1)
    bus.publish("e", 2)
    assert got == [("once", 1), ("always", 1), ("always", 2)]


def test_on_decorator_returns_function():
    bus, got = EventBus(), []

    @bus.on("ping")
    def handler(p):
        got.append(p)
        return "direct"
    bus.publish("ping", "x")
    assert got == ["x"] and handler("y") == "direct"


def test_register_user_is_decoupled():
    # decoupled = no per-handler parameters; names are up to you
    assert len(inspect.signature(register_user).parameters) == 3
    bus, users, mails, audit = EventBus(), [], [], []
    bus.subscribe("user_registered", lambda n: mails.append(f"welcome {n}"))
    bus.subscribe("user_registered", lambda n: audit.append(f"registered {n}"))
    register_user(bus, users, "ann")
    assert users == ["ann"] and mails == ["welcome ann"] and audit == ["registered ann"]
