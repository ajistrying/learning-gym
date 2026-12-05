"""Equality and hashing: value objects, entities, and the contract between __eq__ and __hash__.

See lesson.md for the exact behaviour the tests check.
"""

from dataclasses import dataclass


class EmailAddress:
    """A value object: two addresses with the same (normalised) text are the same address."""

    def __init__(self, text: str) -> None:
        raise NotImplementedError

    # TODO: value property, __eq__, __hash__, __repr__


@dataclass
class GeoPoint:  # TODO: make it a hashable, immutable value
    lat: float
    lon: float


@dataclass
class Customer:  # TODO: an entity: equal (and hashed) by id only
    id: int
    name: str
    email: EmailAddress


def unique_customers(customers: list[Customer]) -> list[Customer]:
    raise NotImplementedError


def mailing_list(customers: list[Customer]) -> set[EmailAddress]:
    raise NotImplementedError
