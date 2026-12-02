# Observer: a tiny event system

**Why this exists.** When a user registers, you want to send a welcome mail, write a log line and
track an analytics event. If `register_user` calls all three directly, it depends on mail, logging
and analytics, and every new side effect means editing it. The observer pattern flips this: the
core announces *what happened*; interested parties react.

**First principles**
- A **publisher** emits named events with a payload. **Subscribers** register a handler for an
  event name. Neither imports the other; they share only the event name and payload shape.
- In Python a handler is just a callable `(payload) -> None`. No `Observer` base class needed.
- `subscribe` should return a way to **unsubscribe**, so a subscriber can clean up after itself.
- Iterate over a *copy* of the handler list while publishing, so a handler that subscribes or
  unsubscribes during the event does not break the loop.
- A decorator form (`@bus.on("event")`) is a pleasant way to register: it returns the function
  unchanged, so it is still directly callable and testable.

**Arjan's angle:** he builds this exact event system in a few lines with a dict of lists of
functions, then shows how it untangles a module that "knows too much". Keep it simple and
synchronous until you have a real reason for queues or threads.

## Your task (`exercise.py`)
1. `EventBus` with:
   - `subscribe(event: str, handler: Callable[[Any], None]) -> Callable[[], None]`: returns an
     `unsubscribe()` function (calling it twice is harmless).
   - `publish(event: str, payload: Any = None) -> int`: call handlers in subscription order with
     the payload; return how many were called. Events with no subscribers return 0.
   - `on(event)`: decorator that subscribes the function and returns it unchanged.
2. `register_user(bus: EventBus, users: list[str], name: str) -> None`: append `name` to `users`
   and publish `"user_registered"` with payload `name`. It must not know about any handler.
