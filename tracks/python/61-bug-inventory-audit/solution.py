"""Warehouse inventory: stock per SKU per location, plus the hooks used by the nightly audit job.

The audit job takes a `snapshot()` at midnight, keeps processing shipments, and later compares the
snapshot with the live numbers. If the audit fails it calls `restore(snapshot)` to roll back.
"""
import copy
from collections.abc import Iterator


class OutOfStock(Exception):
    pass


class Inventory:
    def __init__(self) -> None:
        self._stock: dict[str, dict[str, int]] = {}  # sku -> {location: quantity}

    def receive(self, sku: str, location: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        locations = self._stock.setdefault(sku, {})
        locations[location] = locations.get(location, 0) + quantity

    def ship(self, sku: str, location: str, quantity: int) -> None:
        available = self._stock.get(sku, {}).get(location, 0)
        if quantity > available:
            raise OutOfStock(f"{sku}@{location}: want {quantity}, have {available}")
        self._stock[sku][location] = available - quantity

    def quantity(self, sku: str, location: str | None = None) -> int:
        locations = self._stock.get(sku, {})
        if location is not None:
            return locations.get(location, 0)
        return sum(locations.values())

    def skus(self) -> list[str]:
        return sorted(self._stock)

    def __iter__(self) -> Iterator[tuple[str, str, int]]:
        for sku, locations in sorted(self._stock.items()):
            for location, qty in sorted(locations.items()):
                yield sku, location, qty

    def snapshot(self) -> dict[str, dict[str, int]]:
        """An independent copy for the audit: later stock movements must not change it."""
        return copy.deepcopy(self._stock)  # dict() copies only the outer level; inner dicts were shared

    def restore(self, snapshot: dict[str, dict[str, int]]) -> None:
        """Roll back to a snapshot. The caller may restore from the same snapshot again later."""
        self._stock = copy.deepcopy(snapshot)

    def purge_empty(self) -> list[str]:
        """Drop locations holding 0 units, then SKUs with no locations left. Returns the purged SKUs."""
        purged = []
        for sku, locations in list(self._stock.items()):  # iterate a copy: we delete as we go
            for location, qty in list(locations.items()):
                if qty == 0:
                    del locations[location]
            if not locations:
                del self._stock[sku]
                purged.append(sku)
        return sorted(purged)


def diff(before: dict[str, dict[str, int]], after: dict[str, dict[str, int]]) -> dict[tuple[str, str], int]:
    """Quantity change per (sku, location) between two snapshots; unchanged pairs are left out."""
    changes = {}
    for sku in before.keys() | after.keys():
        b, a = before.get(sku, {}), after.get(sku, {})
        for location in b.keys() | a.keys():
            delta = a.get(location, 0) - b.get(location, 0)
            if delta:
                changes[(sku, location)] = delta
    return changes
