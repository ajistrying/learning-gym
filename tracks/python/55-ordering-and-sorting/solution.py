"""Ordering: rich comparisons, total_ordering, dataclass(order=True), multi-key sorts."""

from dataclasses import dataclass, field
from functools import total_ordering


@total_ordering
class Version:
    def __init__(self, text: str) -> None:
        core, dash, pre = text.strip().partition("-")
        parts = core.split(".")
        if not 2 <= len(parts) <= 3 or not all(p.isdigit() for p in parts) or (dash and not pre):
            raise ValueError(f"not a version: {text!r}")
        numbers = [int(p) for p in parts] + [0] * (3 - len(parts))
        self.release: tuple[int, int, int] = (numbers[0], numbers[1], numbers[2])
        self.pre: str | None = pre or None

    def _key(self) -> tuple:
        # a final release sorts after its pre-releases: False < True
        return (self.release, self.pre is None, self.pre or "")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __str__(self) -> str:
        text = ".".join(map(str, self.release))
        return f"{text}-{self.pre}" if self.pre else text

    def __repr__(self) -> str:
        return f"Version({str(self)!r})"


@dataclass(order=True, frozen=True)
class Ticket:
    priority: int
    created: int
    title: str = field(compare=False)


@dataclass(frozen=True)
class Release:
    name: str
    version: Version
    downloads: int


def sort_releases(releases: list[Release]) -> list[Release]:
    # sort is stable: sort by the secondary key first, then by the primary one
    by_name = sorted(releases, key=lambda r: r.name)
    return sorted(by_name, key=lambda r: r.version, reverse=True)
