from dataclasses import dataclass, field


class InsufficientFunds(Exception):
    pass


@dataclass
class Wallet:
    balance: int


@dataclass
class Customer:
    name: str
    wallet: Wallet


class Paperboy:
    def __init__(self):
        self.collected = 0

    def collect(self, customer, amount):
        # Reaches through the customer into the wallet: a Demeter violation.
        if customer.wallet.balance < amount:
            raise InsufficientFunds(customer.name)
        customer.wallet.balance -= amount
        self.collected += amount


@dataclass
class Product:
    name: str
    price: int


@dataclass
class OrderLine:
    product: Product
    qty: int


@dataclass
class Order:
    lines: list[OrderLine] = field(default_factory=list)


def invoice_total(order):
    # Feature envy: everything here is about Order's and OrderLine's data.
    total = 0
    for line in order.lines:
        total += line.product.price * line.qty
    return total
