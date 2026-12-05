import heapq
from bisect import bisect_right
from dataclasses import dataclass, field


@dataclass
class _Account:
    balance: int = 0
    outgoing: int = 0  # money that left via transfers and executed payments


@dataclass
class _Payment:
    account_id: str
    amount: int
    due: int
    pending: bool = True


@dataclass
class _History:
    """Balance of one account id over time; None marks 'did not exist'."""
    times: list[int] = field(default_factory=list)
    balances: list[int | None] = field(default_factory=list)

    def record(self, timestamp: int, balance: int | None) -> None:
        self.times.append(timestamp)
        self.balances.append(balance)

    def at(self, timestamp: int) -> int | None:
        i = bisect_right(self.times, timestamp) - 1
        return self.balances[i] if i >= 0 else None


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, _Account] = {}
        self._history: dict[str, _History] = {}
        self._payments: dict[str, _Payment] = {}
        self._queue: list[tuple[int, int, str]] = []  # (due, sequence, payment_id)

    # ---- level 1 ----

    def create_account(self, timestamp: int, account_id: str) -> bool:
        self._process(timestamp)
        if account_id in self._accounts:
            return False
        self._accounts[account_id] = _Account()
        self._record(timestamp, account_id)
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self._process(timestamp)
        account = self._accounts.get(account_id)
        if account is None:
            return None
        account.balance += amount
        self._record(timestamp, account_id)
        return account.balance

    def transfer(self, timestamp: int, source_id: str, target_id: str, amount: int) -> int | None:
        self._process(timestamp)
        source, target = self._accounts.get(source_id), self._accounts.get(target_id)
        if source is None or target is None or source_id == target_id or source.balance < amount:
            return None
        self._withdraw(timestamp, source_id, amount)
        target.balance += amount
        self._record(timestamp, target_id)
        return source.balance

    # ---- level 2 ----

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self._process(timestamp)
        ranked = sorted(self._accounts.items(), key=lambda kv: (-kv[1].outgoing, kv[0]))
        return [f"{account_id}({acc.outgoing})" for account_id, acc in ranked[:n]]

    # ---- level 3 ----

    def schedule_payment(self, timestamp: int, account_id: str, amount: int, delay: int) -> str | None:
        self._process(timestamp)
        if account_id not in self._accounts:
            return None
        sequence = len(self._payments) + 1
        payment_id = f"payment{sequence}"
        self._payments[payment_id] = _Payment(account_id, amount, timestamp + delay)
        heapq.heappush(self._queue, (timestamp + delay, sequence, payment_id))
        return payment_id

    def cancel_payment(self, timestamp: int, account_id: str, payment_id: str) -> bool:
        self._process(timestamp)
        payment = self._payments.get(payment_id)
        if payment is None or not payment.pending or payment.account_id != account_id:
            return False
        payment.pending = False  # its queue entry is skipped when popped
        return True

    # ---- level 4 ----

    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        self._process(timestamp)
        if account_id_1 == account_id_2 or account_id_1 not in self._accounts or account_id_2 not in self._accounts:
            return False
        kept, gone = self._accounts[account_id_1], self._accounts.pop(account_id_2)
        kept.balance += gone.balance
        kept.outgoing += gone.outgoing
        for payment in self._payments.values():
            if payment.pending and payment.account_id == account_id_2:
                payment.account_id = account_id_1
        self._record(timestamp, account_id_1)
        self._record(timestamp, account_id_2)
        return True

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        self._process(timestamp)
        history = self._history.get(account_id)
        return history.at(time_at) if history else None

    # ---- helpers ----

    def _process(self, timestamp: int) -> None:
        """Run every payment due at or before `timestamp`, by due time then creation order."""
        while self._queue and self._queue[0][0] <= timestamp:
            due, _, payment_id = heapq.heappop(self._queue)
            payment = self._payments[payment_id]
            if not payment.pending:
                continue
            payment.pending = False
            if self._accounts[payment.account_id].balance >= payment.amount:
                self._withdraw(due, payment.account_id, payment.amount)

    def _withdraw(self, timestamp: int, account_id: str, amount: int) -> None:
        account = self._accounts[account_id]
        account.balance -= amount
        account.outgoing += amount
        self._record(timestamp, account_id)

    def _record(self, timestamp: int, account_id: str) -> None:
        account = self._accounts.get(account_id)
        self._history.setdefault(account_id, _History()).record(timestamp, account.balance if account else None)
