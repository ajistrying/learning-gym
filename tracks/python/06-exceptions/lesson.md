# Exceptions done right

**Why this exists.** Errors are part of your API. `except Exception: pass` hides bugs; raising bare
`Exception("oops")` forces callers to parse messages. Good error design tells callers *what* went
wrong in a way their code can act on.

**First principles**
- Build a small **hierarchy**: one base class for your domain (`BankError`), specific subclasses
  for situations callers may handle differently. Callers catch the base or a subclass.
- Put data on the exception (`needed`, `available`), not only in the message.
- Domain errors (insufficient funds) are different from programmer errors (negative amount).
  Use built-ins like `ValueError` for the latter.
- When translating a low-level error into a domain one, use `raise NewError(...) from err`. The
  original is kept as `__cause__`, so nothing is lost when debugging.
- Don't swallow. Catch only what you can handle, as narrowly as possible, and let the rest go.
- Validate *before* mutating so a failed operation leaves state unchanged.

**Arjan's angle:** exceptions should make failure explicit and local. Catch at the boundary where
you can do something useful (show a message, retry, roll back), not deep inside every function.

## Your task (`exercise.py`)
1. `BankError(Exception)`; `InsufficientFunds(BankError)` with attributes `needed` and `available`;
   `AccountNotFound(BankError)` with attribute `account_id`.
2. `class Bank` wrapping `accounts: dict[str, int]` (balances in cents):
   - `balance(account_id)` -> int, raises `AccountNotFound` for unknown ids (not `KeyError`).
   - `withdraw(account_id, amount)`: `ValueError` if `amount <= 0`; `InsufficientFunds` if the
     balance is too low (with `needed=amount`, `available=balance`).
   - `transfer(src, dst, amount)`: atomic. If anything fails (unknown account, too little money,
     bad amount), no balance changes.
3. `ConfigError(Exception)` and `load_config(text: str) -> dict`: parse JSON. Invalid JSON raises
   `ConfigError` chained `from` the original `json.JSONDecodeError`. Valid JSON that is not an
   object, or lacks a `"name"` key, raises `ConfigError` too.
