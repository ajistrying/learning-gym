"""Login gate: every policy number has a name, every status and role is an enum member."""
from enum import StrEnum

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15
PASSWORD_MAX_AGE_DAYS = 90
ADMIN_PASSWORD_MAX_AGE_DAYS = 30
EXPIRY_WARNING_DAYS = 14


class AccountStatus(StrEnum):
    OK = "ok"
    WARN = "warn"
    EXPIRED = "expired"
    LOCKED = "locked"


class Role(StrEnum):
    ADMIN = "adm"
    USER = "usr"


def account_status(failed_attempts: int, minutes_since_last_failure: int,
                   password_age_days: int, role: str) -> AccountStatus:
    if failed_attempts >= MAX_FAILED_ATTEMPTS and minutes_since_last_failure < LOCKOUT_MINUTES:
        return AccountStatus.LOCKED
    max_age = ADMIN_PASSWORD_MAX_AGE_DAYS if role == Role.ADMIN else PASSWORD_MAX_AGE_DAYS
    if password_age_days > max_age:
        return AccountStatus.EXPIRED
    if password_age_days > max_age - EXPIRY_WARNING_DAYS:
        return AccountStatus.WARN
    return AccountStatus.OK
