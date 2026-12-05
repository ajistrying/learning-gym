# Refactoring rep: magic numbers and strings → named constants and enums

**The smell.** `if password_age_days > 76` — why 76? (It's 90 days minus a 14-day warning window,
computed by hand once.) `role == "adm"` — is it `"adm"` or `"admin"` in the user table? One typo
in a string literal is a silent `False`, not an error.

**Why it hurts.** Policy values hide inside logic, so changing the policy means grepping for `90`
and hoping you find the right ones (and not the unrelated `90` in the retry code). Derived values
like `76` drift: change 90 to 60 and 76 stays. Strings compared by hand invite typos that no tool
catches.

**The move: replace magic number with symbolic constant (and type code with an enum)**
1. For each literal, ask what it *means* and give it an UPPER_CASE module constant. If a number is
   derived from others (`76`), express the derivation (`max_age - EXPIRY_WARNING_DAYS`) instead
   of naming the result.
2. A fixed set of string values (statuses, roles) becomes an `enum.StrEnum`. Members still compare
   equal to the raw strings (`AccountStatus.LOCKED == "locked"`), so callers and stored data keep
   working while new code gets autocomplete and typo-safety.
3. Return enum members instead of strings.
4. Once the rule is expressed in names, look again: the admin branch and the user branch are the
   same rule with a different maximum age.

## Your task (`exercise.py`)
`account_status(failed_attempts, minutes_since_last_failure, password_age_days, role)` keeps its
signature and current answers, and:

1. Module constants `MAX_FAILED_ATTEMPTS = 5`, `LOCKOUT_MINUTES = 15`,
   `PASSWORD_MAX_AGE_DAYS = 90`, `ADMIN_PASSWORD_MAX_AGE_DAYS = 30`, `EXPIRY_WARNING_DAYS = 14`.
2. `AccountStatus(StrEnum)` with exactly `OK="ok"`, `WARN="warn"`, `EXPIRED="expired"`,
   `LOCKED="locked"`; `Role(StrEnum)` with exactly `ADMIN="adm"`, `USER="usr"`.
3. The function returns `AccountStatus` members, and its source contains no literal other than
   `0`, `1`, `None` or booleans (checked with `ast`; this bans `"adm"` and `76` alike).
4. **New rule:** admins get the same warning window: `WARN` when the password is older than
   `ADMIN_PASSWORD_MAX_AGE_DAYS - EXPIRY_WARNING_DAYS` days (17..30 → warn, 31 → expired).

## How this connects
- **03-enums-match**: `StrEnum` basics; here it rescues an existing stringly-typed API.
- **16-kata-primitive-obsession**: the bigger version of the same instinct: give meaning a type.
- **42-rep-shotgun-surgery**: once constants have names, the next step is putting related ones
  together in one place.
