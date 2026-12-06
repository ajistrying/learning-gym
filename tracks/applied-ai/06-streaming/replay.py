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

    def stream(self, **kwargs) -> "FakeMessageStream":
        """Local extension for this exercise: replays a recorded stream. `fixtures/<name>.chunks.json` holds the
        real text deltas captured while recording; `<name>.json` is the final message they add up to."""
        self._c.requests.append(kwargs)
        if not self._c._queue:
            raise AssertionError(f"Unexpected API call #{len(self._c.requests)}: no recorded response left.")
        nxt = self._c._queue.pop(0)
        if isinstance(nxt, BaseException):
            raise nxt
        msg = load(nxt) if isinstance(nxt, str) else nxt
        chunks_file = FIXTURES / f"{nxt}.chunks.json"
        chunks = json.loads(chunks_file.read_text()) if isinstance(nxt, str) and chunks_file.exists() else \
            ["".join(b.text for b in msg.content if b.type == "text")]
        self._c.last_stream = FakeMessageStream(msg, chunks, self._c.on_chunk)
        return self._c.last_stream


class FakeMessageStream:
    """The slice of anthropic's MessageStream this exercise uses: a context manager with `.text_stream`,
    `.get_final_message()` and `.close()`. It records how far the consumer read, for the cancel test."""

    def __init__(self, message: Message, chunks: list[str], on_chunk=None):
        self._message, self._chunks, self._on_chunk = message, chunks, on_chunk
        self.consumed = 0
        self.closed = False
        self.final_message_called = False
        self.text_stream = self._text()

    def _text(self):
        for i, chunk in enumerate(self._chunks):
            if self.closed:
                return
            if self._on_chunk:
                self._on_chunk(i)  # tests use this to advance a fake clock (network time before chunk i)
            self.consumed += 1
            yield chunk

    def get_final_message(self) -> Message:
        """Like the real one: reads the rest of the stream first, then returns the accumulated message."""
        self.final_message_called = True
        for _ in self.text_stream:
            pass
        return self._message

    def close(self) -> None:
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> None:
        self.close()


class ReplayClient:
    """`ReplayClient("weather_turn1", "weather_turn2")` replays those fixtures in order; items may also be
    Message objects or exceptions (e.g. an anthropic.RateLimitError) to simulate failures."""

    def __init__(self, *responses):
        self._queue = list(responses)
        self.requests: list[dict] = []
        self.messages = _Messages(self)
        self.on_chunk = None  # optional callable(i), called before each streamed chunk
        self.last_stream: FakeMessageStream | None = None


def live_client() -> anthropic.Anthropic:
    return anthropic.Anthropic()


def record(name: str, **kwargs) -> Message:
    """Authoring only: real call, saved as a fixture. Keep max_tokens small; this spends real money."""
    msg = anthropic.Anthropic().messages.create(**kwargs)
    FIXTURES.mkdir(exist_ok=True)
    (FIXTURES / f"{name}.json").write_text(json.dumps(msg.model_dump(mode="json"), indent=2))
    return msg
