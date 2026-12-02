import pytest

import exercise
from exercise import Customer, InsufficientFunds, Order, OrderLine, Paperboy, Product, Wallet


def test_wallet_withdraw():
    w = Wallet(100)
    w.withdraw(30)
    assert w.balance == 70
    with pytest.raises(InsufficientFunds):
        w.withdraw(71)
    assert w.balance == 70


def test_customer_only_tells_the_wallet():
    class CardOnlyWallet:  # no balance attribute at all
        def __init__(self):
            self.charged = []

        def withdraw(self, amount):
            self.charged.append(amount)

    w = CardOnlyWallet()
    assert Customer("ann", w).pay(25) == 25
    assert w.charged == [25]


def test_paperboy_only_talks_to_the_customer():
    class Payer:  # no wallet at all, only the interface Paperboy should need
        def pay(self, amount):
            return amount

    boy = Paperboy()
    boy.collect(Payer(), 5)
    boy.collect(Customer("bob", Wallet(10)), 7)
    assert boy.collected == 12
    with pytest.raises(InsufficientFunds):
        boy.collect(Customer("cy", Wallet(1)), 2)
    assert boy.collected == 12


def test_order_total():
    line = OrderLine(Product("pen", 150), 3)
    assert line.total() == 450
    assert Order([line, OrderLine(Product("pad", 200), 1)]).total() == 650
    assert Order().total() == 0


def test_order_does_not_reach_into_lines():
    class Flat:  # a line with no product, only a total
        def total(self):
            return 99
    assert Order([Flat(), Flat()]).total() == 198
    assert not hasattr(exercise, "invoice_total")
