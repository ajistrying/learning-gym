class Bank:
    """A simple banking system. Amounts are positive ints.

    Every method takes the current `timestamp` first. Timestamps are ints and never decrease
    between calls. Level 3 adds scheduled payments: at the start of EVERY call, run the payments
    that are due at or before that call's timestamp.
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def create_account(self, timestamp: int, account_id: str) -> bool:
        """Open an account with balance 0. False if it already exists."""
        raise NotImplementedError

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        """Add money. Returns the new balance, or None if the account doesn't exist."""
        raise NotImplementedError

    def transfer(self, timestamp: int, source_id: str, target_id: str, amount: int) -> int | None:
        """Move money. Returns the source's new balance.

        None if either account doesn't exist, source == target, or the source has less than `amount`.
        """
        raise NotImplementedError

    # ---- level 2 ----

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        """Top `n` accounts by total outgoing money as "id(total)".

        Outgoing = successful transfers out (+ executed payments from level 3).
        Sorted by total descending, then account id ascending. All accounts if fewer than n.
        """
        raise NotImplementedError

    # ---- level 3 ----

    def schedule_payment(self, timestamp: int, account_id: str, amount: int, delay: int) -> str | None:
        """Schedule a withdrawal at `timestamp + delay`. Returns "payment1", "payment2", ...

        (a counter across the whole bank), or None if the account doesn't exist. A due payment
        with insufficient funds is skipped for good.
        """
        raise NotImplementedError

    def cancel_payment(self, timestamp: int, account_id: str, payment_id: str) -> bool:
        """Cancel a pending payment of this account. False if unknown, not this account's, or no longer pending."""
        raise NotImplementedError

    # ---- level 4 ----

    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        """Merge account 2 into account 1 (balance, outgoing total, pending payments); account 2 is removed.

        False if the ids are equal or either account doesn't exist.
        """
        raise NotImplementedError

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        """The balance `account_id` had at `time_at` (<= timestamp), or None if it didn't exist then."""
        raise NotImplementedError
