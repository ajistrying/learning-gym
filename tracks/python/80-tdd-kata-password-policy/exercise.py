"""TDD kata: a password policy checker. The spec is in lesson.md; write BOTH halves here.

Work in tiny red-green-refactor loops: add ONE failing test, make it pass with the simplest code,
tidy up, repeat. Keep the implementation and the tests in this one file.

Rule for your tests: call `check_password(...)` by that name (not a helper of your own). The grader
swaps that name for its reference implementation and for planted buggy variants.
"""
COMMON_PASSWORDS = {"password1234", "qwertyuiop12", "letmein12345", "123456789012"}


def check_password(password: str, username: str = "") -> list[str]:
    raise NotImplementedError


# ---------- tests ----------

def test_short_password_is_too_short():
    assert check_password("abc") == ["too_short"]


# TODO: next failing test, then the code to make it pass. Repeat.
