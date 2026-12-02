import inspect
import shlex
from collections.abc import Callable
from datetime import datetime
from typing import Protocol


class UnknownCommandError(LookupError):
    """Raised when no command is registered under a name."""


class Command(Protocol):
    def run(self, args: list[str]) -> str: ...


class Registry:
    def __init__(self) -> None:
        pass  # TODO: storage for name -> command class

    def register(self, name: str) -> Callable[[type], type]:
        raise NotImplementedError

    def get(self, name: str) -> type:
        raise NotImplementedError

    def names(self) -> list[str]:
        raise NotImplementedError


class Dispatcher:
    def __init__(self, registry: Registry, **services: object) -> None:
        raise NotImplementedError

    def dispatch(self, line: str) -> str:
        raise NotImplementedError


registry = Registry()


# TODO: register these on `registry` as "echo" and "now" (see lesson.md)
class EchoCommand:
    def run(self, args: list[str]) -> str:
        raise NotImplementedError


class NowCommand:
    def __init__(self, clock: Callable[[], datetime]) -> None:
        raise NotImplementedError

    def run(self, args: list[str]) -> str:
        raise NotImplementedError
