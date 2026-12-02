from collections import defaultdict
from collections.abc import Callable
from typing import Any

Handler = Callable[[Any], None]


class EventBus:
    def __init__(self) -> None:
        self._handlers: defaultdict[str, list[Handler]] = defaultdict(list)

    def subscribe(self, event: str, handler: Handler) -> Callable[[], None]:
        self._handlers[event].append(handler)

        def unsubscribe() -> None:
            if handler in self._handlers[event]:
                self._handlers[event].remove(handler)

        return unsubscribe

    def publish(self, event: str, payload: Any = None) -> int:
        handlers = list(self._handlers.get(event, ()))
        for handler in handlers:
            handler(payload)
        return len(handlers)

    def on(self, event: str) -> Callable[[Handler], Handler]:
        def register(handler: Handler) -> Handler:
            self.subscribe(event, handler)
            return handler

        return register


def register_user(bus: EventBus, users: list[str], name: str) -> None:
    users.append(name)
    bus.publish("user_registered", name)
