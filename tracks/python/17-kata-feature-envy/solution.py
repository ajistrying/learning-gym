from dataclasses import dataclass, field


class InsufficientFunds(Exception):
    pass


@dataclass
class Wallet:
    balance: int

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:
            raise InsufficientFunds(f"need {amount}, have {self.balance}")
        self.balance -= amount


@dataclass
class Customer:
    name: str
    wallet: Wallet

    def pay(self, amount: int) -> int:
        self.wallet.withdraw(amount)
        return amount


class Paperboy:
    def __init__(self) -> None:
        self.collected = 0

    def collect(self, customer: Customer, amount: int) -> None:
        self.collected += customer.pay(amount)


@dataclass
class Product:
    name: str
    price: int


@dataclass
class OrderLine:
    product: Product
    qty: int

    def total(self) -> int:
        return self.product.price * self.qty


@dataclass
class Order:
    lines: list[OrderLine] = field(default_factory=list)

    def total(self) -> int:
        return sum(line.total() for line in self.lines)
