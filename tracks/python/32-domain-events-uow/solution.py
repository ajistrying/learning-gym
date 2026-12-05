"""Bank transfers with an aggregate that records events, a unit of work and a message bus."""
from collections.abc import Callable, Iterator
from dataclasses import dataclass

# ---------- domain ----------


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
        self.id = id
        self.balance = balance
        self.events: list[Event] = []

    def deposit(self, amount: int) -> None:
        self.balance += amount
        self.events.append(Deposited(self.id, amount))

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:
            raise InsufficientFunds(f"{self.id}: balance {self.balance}, wanted {amount}")
        self.balance -= amount
        self.events.append(Withdrawn(self.id, amount))
        if self.balance < self.LOW_BALANCE:
            self.events.append(LowBalance(self.id, self.balance))


# ---------- persistence ----------


class AccountRepository:
    """In-memory adapter: loads fresh Account objects from stored balances and tracks them."""

    def __init__(self, balances: dict[str, int]) -> None:
        self._balances = balances
        self.seen: dict[str, Account] = {}

    def get(self, account_id: str) -> Account:
        if account_id not in self.seen:
            self.seen[account_id] = Account(account_id, self._balances[account_id])
        return self.seen[account_id]


class UnitOfWork:
    """Nothing reaches `balances` (the 'database') unless commit() is called."""

    def __init__(self, balances: dict[str, int]) -> None:
        self._balances = balances
        self.accounts = AccountRepository(balances)

    def __enter__(self) -> "UnitOfWork":
        self.accounts = AccountRepository(self._balances)
        return self

    def __exit__(self, *exc: object) -> None:
        self.rollback()

    def commit(self) -> None:
        for account in self.accounts.seen.values():
            self._balances[account.id] = account.balance

    def rollback(self) -> None:
        pass  # in memory, "rollback" is simply never writing; a SQL adapter would call conn.rollback()

    def collect_new_events(self) -> Iterator[Event]:
        for account in self.accounts.seen.values():
            while account.events:
                yield account.events.pop(0)


# ---------- message bus + service ----------

Handler = Callable[[Event], None]


class MessageBus:
    def __init__(self, handlers: dict[type, list[Handler]]) -> None:
        self.handlers = handlers

    def handle(self, event: Event) -> None:
        for handler in self.handlers.get(type(event), []):
            handler(event)


def transfer(uow: UnitOfWork, bus: MessageBus, source: str, target: str, amount: int) -> None:
    if amount <= 0:
        raise ValueError("amount must be positive")
    if source == target:
        raise ValueError("cannot transfer to the same account")
    with uow:
        uow.accounts.get(source).withdraw(amount)
        uow.accounts.get(target).deposit(amount)
        uow.commit()
    for event in uow.collect_new_events():  # only after a successful commit
        bus.handle(event)
