"""Bank transfers: aggregate + domain events + unit of work + message bus. See lesson.md."""
from collections.abc import Callable, Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Deposited:
    account_id: str
    amount: int


@dataclass(frozen=True)
class Withdrawn:
    account_id: str
    amount: int


@dataclass(frozen=True)
class LowBalance:
    account_id: str
    balance: int


Event = Deposited | Withdrawn | LowBalance


class InsufficientFunds(Exception):
    pass


class Account:
    LOW_BALANCE = 1000  # cents

    def __init__(self, id: str, balance: int = 0) -> None:
        raise NotImplementedError

    def deposit(self, amount: int) -> None:
        raise NotImplementedError

    def withdraw(self, amount: int) -> None:
        raise NotImplementedError


class AccountRepository:
    def __init__(self, balances: dict[str, int]) -> None:
        raise NotImplementedError

    def get(self, account_id: str) -> Account:
        raise NotImplementedError


class UnitOfWork:
    def __init__(self, balances: dict[str, int]) -> None:
        raise NotImplementedError

    def __enter__(self) -> "UnitOfWork":
        raise NotImplementedError

    def __exit__(self, *exc: object) -> None:
        raise NotImplementedError

    def commit(self) -> None:
        raise NotImplementedError

    def rollback(self) -> None:
        raise NotImplementedError

    def collect_new_events(self) -> Iterator[Event]:
        raise NotImplementedError


Handler = Callable[[Event], None]


class MessageBus:
    def __init__(self, handlers: dict[type, list[Handler]]) -> None:
        raise NotImplementedError

    def handle(self, event: Event) -> None:
        raise NotImplementedError


def transfer(uow: UnitOfWork, bus: MessageBus, source: str, target: str, amount: int) -> None:
    raise NotImplementedError
