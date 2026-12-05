"""Login gate for an internal admin portal. Called after every sign-in attempt.

Security asked "how long is the lockout, and why do admins expire at 30?" and nobody could answer
without reading the code. What is 76? Is "adm" the same as "admin" in the user table?

TODO (see lesson.md): replace every magic number and string with named constants and two
StrEnums, then add the admin expiry warning.
"""


def account_status(failed_attempts: int, minutes_since_last_failure: int,
                   password_age_days: int, role: str) -> str:
    if failed_attempts >= 5 and minutes_since_last_failure < 15:
        return "locked"
    if role == "adm":
        if password_age_days > 30:
            return "expired"
        return "ok"
    if password_age_days > 90:
        return "expired"
    if password_age_days > 76:
        return "warn"
    return "ok"
