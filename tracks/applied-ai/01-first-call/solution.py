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
    return "".join(b.text for b in message.content if b.type == "text")


def cost_usd(model: str, usage) -> float:
    if model not in PRICES:
        raise KeyError(f"no price for {model!r}")
    inp, out = PRICES[model]
    return (usage.input_tokens * inp + usage.output_tokens * out) / 1_000_000


def ask(client, question: str, *, system: str | None = None, model: str = DEFAULT_MODEL,
        max_tokens: int = 1024) -> Reply:
    kwargs = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": question}]}
    if system is not None:
        kwargs["system"] = system
    msg = client.messages.create(**kwargs)

    if msg.stop_reason == "refusal":
        raise Refused(msg.stop_details.category if msg.stop_details else None)
    if msg.stop_reason == "max_tokens":
        raise Truncated(text_of(msg))
    if msg.stop_reason not in ("end_turn", "stop_sequence"):
        raise UnexpectedStop(msg.stop_reason)
    return Reply(text_of(msg), msg.stop_reason, msg.usage.input_tokens, msg.usage.output_tokens,
                 cost_usd(model, msg.usage))
