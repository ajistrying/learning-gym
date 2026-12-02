import json


class Bank:
    def __init__(self, accounts: dict[str, int]) -> None:
        self.accounts = accounts

    def withdraw(self, account_id, amount):
        try:
            self.accounts[account_id] -= amount
        except Exception:
            pass  # TODO: this swallows every error. Redesign (see lesson.md)


# TODO: BankError, InsufficientFunds, AccountNotFound, ConfigError, load_config
