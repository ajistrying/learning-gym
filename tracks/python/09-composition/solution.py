from collections.abc import Callable, Iterable

Formatter = Callable[[str], str]


class EmailChannel:
    def deliver(self, to: str, message: str) -> str:
        return f"email:{to}:{message}"


class SMSChannel:
    def deliver(self, to: str, message: str) -> str:
        return f"sms:{to}:{message[:20]}"


def upper(message: str) -> str:
    return message.upper()


def signed(signature: str) -> Formatter:
    return lambda message: f"{message} -- {signature}"


class Notifier:
    def __init__(self, channel: EmailChannel | SMSChannel, formatters: Iterable[Formatter] = ()) -> None:
        self.channel = channel
        self.formatters = list(formatters)
        self.sent: list[str] = []

    def send(self, to: str, message: str) -> str:
        for fmt in self.formatters:
            message = fmt(message)
        out = self.channel.deliver(to, message)
        self.sent.append(out)
        return out
