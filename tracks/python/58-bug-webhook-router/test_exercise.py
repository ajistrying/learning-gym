import inspect

import pytest

from exercise import WebhookRouter


class FakeSender:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict]] = []

    def __call__(self, integration: str, event_type: str, payload: dict) -> None:
        self.calls.append((integration, event_type, payload))


INTEGRATIONS = {
    "slack": ["order.created", "order.refunded"],
    "crm": ["order.created", "customer.updated"],
    "warehouse": ["order.paid"],
}


def test_manual_subscribe_and_failure_isolation():
    # passes before the fix too: keep it passing
    router = WebhookRouter()
    seen = []
    router.subscribe("order.created", "audit", seen.append)
    router.subscribe("order.created", "flaky", lambda p: 1 / 0)
    router.subscribe("order.created", "mailer", seen.append)
    report = router.dispatch("order.created", {"id": 1})
    assert report.delivered == ["audit", "mailer"]
    assert report.failed == ["flaky"]
    assert not report.ok
    assert seen == [{"id": 1}, {"id": 1}]


def test_unsubscribe_and_unknown_event():
    # passes before the fix too
    router = WebhookRouter()
    router.load_integrations(INTEGRATIONS, FakeSender())
    router.unsubscribe("crm")
    assert router.subscribers("order.created") == ["slack"]
    assert router.dispatch("nobody.cares", {}).delivered == []


def test_each_integration_receives_its_own_events():
    router, send = WebhookRouter(), FakeSender()
    router.load_integrations(INTEGRATIONS, send)
    payload = {"order_id": 42}

    router.dispatch("order.created", payload)
    assert send.calls == [("slack", "order.created", payload), ("crm", "order.created", payload)]

    send.calls.clear()
    router.dispatch("order.paid", payload)
    assert send.calls == [("warehouse", "order.paid", payload)]

    send.calls.clear()
    router.dispatch("order.refunded", payload)
    assert send.calls == [("slack", "order.refunded", payload)]


def test_report_matches_who_was_actually_called():
    router, send = WebhookRouter(), FakeSender()
    router.load_integrations(INTEGRATIONS, send)
    report = router.dispatch("customer.updated", {"customer": 7})
    assert report.delivered == ["crm"]
    assert [c[0] for c in send.calls] == ["crm"]
    assert send.calls[0][1] == "customer.updated"


@pytest.mark.parametrize("signal", [KeyboardInterrupt, SystemExit])
def test_shutdown_signals_are_not_swallowed(signal):
    router = WebhookRouter()
    calls = []

    def stop(payload):
        raise signal()

    router.subscribe("order.created", "slow", stop)
    router.subscribe("order.created", "after", calls.append)
    with pytest.raises(signal):
        router.dispatch("order.created", {})
    assert calls == []


def test_public_api_unchanged():
    params = inspect.signature(WebhookRouter.load_integrations).parameters
    assert list(params) == ["self", "integrations", "send"]
