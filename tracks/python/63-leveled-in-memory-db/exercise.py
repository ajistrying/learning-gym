class InMemoryDB:
    """An in-memory database of records (by key), each holding fields with string values.

    Every method takes the current `timestamp` first. Timestamps are ints and never decrease
    between calls. Levels 1-2 can ignore them; level 3 (TTL) and level 4 (backups) need them.
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        """Set `field` of record `key` to `value`, creating the record if needed. Overwrites."""
        raise NotImplementedError

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        """The field's value, or None if the record or field doesn't exist."""
        raise NotImplementedError

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        """Remove the field. True if it existed, False otherwise."""
        raise NotImplementedError

    # ---- level 2 ----

    def scan(self, timestamp: int, key: str) -> list[str]:
        """All fields of `key` as "field(value)", sorted by field name. [] if no such record."""
        raise NotImplementedError

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        """Like scan, but only fields whose name starts with `prefix`."""
        raise NotImplementedError

    # ---- level 3 ----

    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None:
        """Like set, but the field exists only during [timestamp, timestamp + ttl)."""
        raise NotImplementedError

    # ---- level 4 ----

    def backup(self, timestamp: int) -> int:
        """Save a snapshot of the database. Returns the number of records with at least one live field."""
        raise NotImplementedError

    def restore(self, timestamp: int, timestamp_to_restore: int) -> bool:
        """Replace the database with the latest backup taken at or before `timestamp_to_restore`.

        Fields with a TTL keep the time they had left when backed up, counted from `timestamp`.
        Returns False (and changes nothing) if there is no such backup.
        """
        raise NotImplementedError
