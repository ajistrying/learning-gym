"""Record/replay for Claude API calls, so exercises grade offline, free and deterministically.

- ReplayClient: a drop-in for `anthropic.Anthropic()` in tests. `client.messages.create(**kwargs)` records the
  request in `client.requests` and returns the next recorded response (a real `anthropic.types.Message`).
- live_client(): a real client for `GYM_LIVE=1` runs (opt-in, costs money); tests marked `live` skip otherwise.
- record(name, **kwargs): authoring helper: make a real call and save the response to fixtures/<name>.json.

Fixtures are real responses captured from the API, so your code is graded against what Claude actually returns.
"""
import json
import os
from pathlib import Path

import anthropic
from anthropic.types import Message

FIXTURES = Path(__file__).parent / "fixtures"
LIVE = os.environ.get("GYM_LIVE") == "1"
LIVE_MODEL = os.environ.get("GYM_LIVE_MODEL", "claude-haiku-5-5")  # cheap model for opt-in live runs


def load(name: str) -> Message:
    return Message.model_validate(json.loads((FIXTURES / f"{name}.json").read_text()))


class _Messages:
    def __init__(self, client: "ReplayClient"):
        self._c = client

    def create(self, **kwargs) -> Message:
        self._c.requests.append(kwargs)
        if not self._c._queue:
            raise AssertionError(f"Unexpected API call #{len(self._c.requests)}: no recorded response left. "
                                 "Your code made more calls than the exercise expects.")
        nxt = self._c._queue.pop(0)
        if isinstance(nxt, BaseException):
            raise nxt
        return load(nxt) if isinstance(nxt, str) else nxt


class ReplayClient:
    """`ReplayClient("weather_turn1", "weather_turn2")` replays those fixtures in order; items may also be
    Message objects or exceptions (e.g. an anthropic.RateLimitError) to simulate failures."""

    def __init__(self, *responses):
        self._queue = list(responses)
        self.requests: list[dict] = []
        self.messages = _Messages(self)


def live_client() -> anthropic.Anthropic:
    return anthropic.Anthropic()


def record(name: str, **kwargs) -> Message:
    """Authoring only: real call, saved as a fixture. Keep max_tokens small; this spends real money."""
    msg = anthropic.Anthropic().messages.create(**kwargs)
    FIXTURES.mkdir(exist_ok=True)
    (FIXTURES / f"{name}.json").write_text(json.dumps(msg.model_dump(mode="json"), indent=2))
    return msg
