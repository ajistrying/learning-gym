"""Ordering: rich comparisons, total_ordering, dataclass(order=True), multi-key sorts.

See lesson.md for the exact behaviour the tests check.
"""

from dataclasses import dataclass


class Version:
    def __init__(self, text: str) -> None:
        raise NotImplementedError

    # TODO: release, pre, __eq__, __lt__ (+ the other comparisons), __hash__, __str__


@dataclass
class Ticket:  # TODO: sortable by (priority, created); title ignored by comparisons
    priority: int
    created: int
    title: str


@dataclass(frozen=True)
class Release:
    name: str
    version: Version
    downloads: int


def sort_releases(releases: list[Release]) -> list[Release]:
    raise NotImplementedError
