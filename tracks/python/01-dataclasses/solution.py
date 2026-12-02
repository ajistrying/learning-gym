from dataclasses import dataclass, field


@dataclass(frozen=True)
class Money:
    amount: int
    currency: str

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError(f"cannot add {self.currency} and {other.currency}")
        return Money(self.amount + other.amount, self.currency)


@dataclass(frozen=True)
class LineItem:
    sku: str
    unit_price: Money
    qty: int = 1

    def total(self) -> Money:
        return Money(self.unit_price.amount * self.qty, self.unit_price.currency)


@dataclass
class Order:
    id: str
    items: list[LineItem] = field(default_factory=list)

    def total(self) -> Money:
        if not self.items:
            raise ValueError("empty order")
        total = self.items[0].total()
        for item in self.items[1:]:
            total = total + item.total()
        return total
