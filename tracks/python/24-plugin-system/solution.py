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
        self._commands: dict[str, type] = {}

    def register(self, name: str) -> Callable[[type], type]:
        def decorator(cls: type) -> type:
            if name in self._commands:
                raise ValueError(f"command {name!r} is already registered")
            self._commands[name] = cls
            return cls
        return decorator

    def get(self, name: str) -> type:
        try:
            return self._commands[name]
        except KeyError:
            raise UnknownCommandError(
                f"unknown command {name!r}; available: {', '.join(self.names()) or '(none)'}"
            ) from None

    def names(self) -> list[str]:
        return sorted(self._commands)


class Dispatcher:
    def __init__(self, registry: Registry, **services: object) -> None:
        self.registry = registry
        self.services = services

    def dispatch(self, line: str) -> str:
        tokens = shlex.split(line)
        if not tokens:
            raise ValueError("empty command line")
        name, *args = tokens
        command: Command = self._build(self.registry.get(name))
        return command.run(args)

    def _build(self, cls: type) -> Command:
        wanted = inspect.signature(cls).parameters
        # Missing required services surface as the TypeError from calling cls.
        return cls(**{k: v for k, v in self.services.items() if k in wanted})


registry = Registry()


@registry.register("echo")
class EchoCommand:
    def run(self, args: list[str]) -> str:
        return " ".join(args)


@registry.register("now")
class NowCommand:
    def __init__(self, clock: Callable[[], datetime]) -> None:
        self.clock = clock

    def run(self, args: list[str]) -> str:
        return self.clock().isoformat()
