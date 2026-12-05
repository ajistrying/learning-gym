"""Routes incoming webhook events to the integrations that subscribed to them.

Integrations are configured as {integration name: [event types it wants]}. For each pair the router
registers a handler that forwards the payload through `send(integration, event_type, payload)`, the
HTTP client used in production (tests pass a fake).
"""
import logging
from collections.abc import Callable
from dataclasses import dataclass, field

log = logging.getLogger(__name__)

Handler = Callable[[dict], None]
Sender = Callable[[str, str, dict], None]


@dataclass
class DeliveryReport:
    event_type: str
    delivered: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failed


class WebhookRouter:
    def __init__(self) -> None:
        self._routes: dict[str, list[tuple[str, Handler]]] = {}

    def subscribe(self, event_type: str, name: str, handler: Handler) -> None:
        self._routes.setdefault(event_type, []).append((name, handler))

    def unsubscribe(self, name: str) -> None:
        """Remove every handler registered under `name`."""
        for event_type, handlers in self._routes.items():
            self._routes[event_type] = [(n, h) for n, h in handlers if n != name]

    def subscribers(self, event_type: str) -> list[str]:
        return [name for name, _ in self._routes.get(event_type, [])]

    def load_integrations(self, integrations: dict[str, list[str]], send: Sender) -> None:
        for name, event_types in integrations.items():
            for event_type in event_types:
                self.subscribe(event_type, name, lambda payload, name=name, event_type=event_type: send(name, event_type, payload))  # bind now

    def dispatch(self, event_type: str, payload: dict) -> DeliveryReport:
        """Call every handler for `event_type`. One failing integration must not stop the others."""
        report = DeliveryReport(event_type)
        for name, handler in self._routes.get(event_type, []):
            try:
                handler(payload)
            except Exception:  # not BaseException: Ctrl-C / SystemExit must still stop the worker
                log.exception("delivery of %s to %s failed", event_type, name)
                report.failed.append(name)
            else:
                report.delivered.append(name)
        return report
