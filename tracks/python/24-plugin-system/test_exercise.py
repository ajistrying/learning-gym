from datetime import datetime
from typing import Protocol

import pytest

import exercise
from exercise import Command, Dispatcher, EchoCommand, NowCommand, Registry, UnknownCommandError

NOW = datetime(2026, 3, 14, 9, 30)


def test_command_is_a_protocol():
    assert Protocol in Command.__mro__


def test_builtins_are_registered_and_dispatched():
    assert exercise.registry.names() == ["echo", "now"]
    assert exercise.registry.get("echo") is EchoCommand
    assert exercise.registry.get("now") is NowCommand
    d = Dispatcher(exercise.registry, clock=lambda: NOW)
    assert d.dispatch("echo hello   world") == "hello world"
    assert d.dispatch('echo "two words" x') == "two words x"
    assert d.dispatch("echo") == ""
    assert d.dispatch("now") == "2026-03-14T09:30:00"


def test_commands_are_testable_without_the_dispatcher():
    assert NowCommand(clock=lambda: NOW).run([]) == "2026-03-14T09:30:00"
    assert EchoCommand().run(["a", "b"]) == "a b"


def test_register_returns_the_class_unchanged():
    reg = Registry()

    class Ping:
        def run(self, args):
            return "pong"

    assert reg.register("ping")(Ping) is Ping
    assert reg.get("ping") is Ping


def test_duplicate_registration_is_rejected():
    reg = Registry()
    reg.register("x")(EchoCommand)
    with pytest.raises(ValueError):
        reg.register("x")(NowCommand)
    assert reg.get("x") is EchoCommand


def test_registries_are_independent():
    reg = Registry()
    assert reg.names() == []
    reg.register("only-here")(EchoCommand)
    assert "only-here" not in exercise.registry.names()


def test_new_command_without_editing_dispatcher():
    reg = Registry()

    @reg.register("deploy")
    class Deploy:
        def __init__(self, deployer, clock):
            self.deployer, self.clock = deployer, clock

        def run(self, args):
            self.deployer.append(args[0])
            return f"deployed {args[0]} at {self.clock():%H:%M}"

    @reg.register("ping")
    class Ping:
        def run(self, args):
            return "pong"

    deployed = []
    d = Dispatcher(reg, deployer=deployed, clock=lambda: NOW, unused_service=object())
    assert d.dispatch("deploy api") == "deployed api at 09:30"
    assert deployed == ["api"]
    assert d.dispatch("ping") == "pong"


def test_unknown_command_names_it_and_lists_available():
    d = Dispatcher(exercise.registry, clock=lambda: NOW)
    with pytest.raises(UnknownCommandError) as info:
        d.dispatch("launch rockets")
    message = str(info.value)
    assert "launch" in message and "echo" in message and "now" in message
    assert issubclass(UnknownCommandError, LookupError)
    with pytest.raises(UnknownCommandError):
        Registry().get("anything")


def test_blank_line_is_rejected():
    d = Dispatcher(exercise.registry)
    with pytest.raises(ValueError):
        d.dispatch("   ")


def test_missing_service_is_a_type_error():
    d = Dispatcher(exercise.registry)  # no clock
    with pytest.raises(TypeError):
        d.dispatch("now")
