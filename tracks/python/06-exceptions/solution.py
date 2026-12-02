import json


class BankError(Exception):
    """Base class for everything the bank domain raises."""


class InsufficientFunds(BankError):
    def __init__(self, needed: int, available: int) -> None:
        super().__init__(f"need {needed}, have {available}")
        self.needed = needed
        self.available = available


class AccountNotFound(BankError):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"no account {account_id!r}")
        self.account_id = account_id


class Bank:
    def __init__(self, accounts: dict[str, int]) -> None:
        self.accounts = accounts

    def balance(self, account_id: str) -> int:
        try:
            return self.accounts[account_id]
        except KeyError:
            raise AccountNotFound(account_id) from None

    def _check_withdrawal(self, account_id: str, amount: int) -> None:
        if amount <= 0:
            raise ValueError(f"amount must be positive, got {amount}")
        available = self.balance(account_id)
        if available < amount:
            raise InsufficientFunds(needed=amount, available=available)

    def withdraw(self, account_id: str, amount: int) -> None:
        self._check_withdrawal(account_id, amount)
        self.accounts[account_id] -= amount

    def transfer(self, src: str, dst: str, amount: int) -> None:
        self.balance(dst)  # validate everything before touching any balance
        self._check_withdrawal(src, amount)
        self.accounts[src] -= amount
        self.accounts[dst] += amount


class ConfigError(Exception):
    pass


def load_config(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as err:
        raise ConfigError(f"invalid JSON: {err}") from err
    if not isinstance(data, dict) or "name" not in data:
        raise ConfigError("config must be an object with a 'name'")
    return data
