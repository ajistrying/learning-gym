"""Equality and hashing: value objects, entities, and the contract between __eq__ and __hash__."""

from dataclasses import dataclass


class EmailAddress:
    """A value object: two addresses with the same (normalised) text are the same address."""

    __slots__ = ("_value",)

    def __init__(self, text: str) -> None:
        value = text.strip().lower()
        local, at, domain = value.partition("@")
        if not at or not local or not domain or "@" in domain:
            raise ValueError(f"not an email address: {text!r}")
        self._value = value

    @property
    def value(self) -> str:
        return self._value

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, EmailAddress):
            return NotImplemented
        return self._value == other._value

    def __hash__(self) -> int:
        return hash(self._value)  # hash exactly what __eq__ compares

    def __repr__(self) -> str:
        return f"EmailAddress({self._value!r})"


@dataclass(frozen=True)
class GeoPoint:
    lat: float
    lon: float


@dataclass(eq=False)
class Customer:
    id: int
    name: str
    email: EmailAddress

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Customer):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)  # id never changes, so the hash is stable even though name can


def unique_customers(customers: list[Customer]) -> list[Customer]:
    return list(dict.fromkeys(customers))


def mailing_list(customers: list[Customer]) -> set[EmailAddress]:
    return {c.email for c in customers}
