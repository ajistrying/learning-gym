DEFAULT_MODEL = "claude-opus-5-5"


class ContextTooLong(Exception):
    pass


class Conversation:
    def __init__(self, client, *, system: str | None = None, model: str = DEFAULT_MODEL, max_tokens: int = 1024,
                 max_input_tokens: int = 100_000):
        self.client, self.system, self.model = client, system, model
        self.max_tokens, self.max_input_tokens = max_tokens, max_input_tokens
        self.messages: list[dict] = []

    def count_tokens(self) -> int:
        """Exact input tokens of the CURRENT history (+ system) via client.messages.count_tokens."""
        raise NotImplementedError

    def trim(self) -> None:
        """Drop the oldest user+assistant pair while count_tokens() > max_input_tokens.
        If only the newest message is left and it still doesn't fit, raise ContextTooLong."""
        raise NotImplementedError

    def send(self, text: str) -> str:
        """Append the user turn, trim, call Claude with the whole history, append and return the reply text.
        On any failure (exception or stop_reason other than end_turn) leave the history as it was before."""
        raise NotImplementedError
