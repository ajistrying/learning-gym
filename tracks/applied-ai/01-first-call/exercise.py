from dataclasses import dataclass

DEFAULT_MODEL = "claude-opus-5-5"

# USD per million tokens: (input, output). Check the pricing page before trusting these in production.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


class AskError(Exception):
    """Base class: the call succeeded (HTTP 200) but did not produce a usable answer."""


class Truncated(AskError):
    def __init__(self, partial: str):
        super().__init__(f"hit max_tokens; partial answer: {partial!r}")
        self.partial = partial


class Refused(AskError):
    def __init__(self, category: str | None):
        super().__init__(f"model refused (category={category})")
        self.category = category


class UnexpectedStop(AskError):
    def __init__(self, stop_reason: str | None):
        super().__init__(f"unexpected stop_reason: {stop_reason}")
        self.stop_reason = stop_reason


@dataclass
class Reply:
    text: str
    stop_reason: str
    input_tokens: int
    output_tokens: int
    cost_usd: float


def text_of(message) -> str:
    """Concatenate the text of every `text` block; skip other block types (thinking, tool_use, ...)."""
    raise NotImplementedError


def cost_usd(model: str, usage) -> float:
    """USD cost of one call from `usage.input_tokens` / `usage.output_tokens` and PRICES. Unknown model -> KeyError."""
    raise NotImplementedError


def ask(client, question: str, *, system: str | None = None, model: str = DEFAULT_MODEL,
        max_tokens: int = 1024) -> Reply:
    """One user turn -> Reply. Check stop_reason BEFORE trusting the content (see lesson.md)."""
    raise NotImplementedError
