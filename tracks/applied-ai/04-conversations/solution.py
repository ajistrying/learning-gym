DEFAULT_MODEL = "claude-opus-5-5"


class ContextTooLong(Exception):
    pass


class Conversation:
    def __init__(self, client, *, system: str | None = None, model: str = DEFAULT_MODEL, max_tokens: int = 1024,
                 max_input_tokens: int = 100_000):
        self.client, self.system, self.model = client, system, model
        self.max_tokens, self.max_input_tokens = max_tokens, max_input_tokens
        self.messages: list[dict] = []

    def _base(self) -> dict:
        kw = {"model": self.model, "messages": self.messages}
        if self.system is not None:
            kw["system"] = self.system
        return kw

    def count_tokens(self) -> int:
        return self.client.messages.count_tokens(**self._base()).input_tokens

    def trim(self) -> None:
        # Drop the oldest user+assistant pair until it fits; history must still start with a user turn.
        while self.count_tokens() > self.max_input_tokens:
            if len(self.messages) <= 1:
                raise ContextTooLong("the newest message alone exceeds max_input_tokens")
            del self.messages[:2]

    def send(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        try:
            self.trim()
            msg = self.client.messages.create(max_tokens=self.max_tokens, **self._base())
            if msg.stop_reason != "end_turn":
                raise RuntimeError(f"turn not completed: stop_reason={msg.stop_reason}")
        except Exception:
            self.messages.pop()  # roll back so the history stays a valid user/assistant alternation
            raise
        reply = "".join(b.text for b in msg.content if b.type == "text")
        self.messages.append({"role": "assistant", "content": reply})
        return reply
