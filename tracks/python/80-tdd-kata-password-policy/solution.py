import re

import pytest

COMMON_PASSWORDS = {"password1234", "qwertyuiop12", "letmein12345", "123456789012"}
RULE_ORDER = ["too_short", "too_long", "edge_whitespace", "repeated", "contains_username", "common"]


def check_password(password: str, username: str = "") -> list[str]:
    failed = {
        "too_short": len(password) < 12,
        "too_long": len(password) > 64,
        "edge_whitespace": password != password.strip(),
        "repeated": re.search(r"(.)\1{3}", password, re.DOTALL) is not None,
        "contains_username": len(username) >= 3 and username.lower() in password.lower(),
        "common": password.lower() in COMMON_PASSWORDS,
    }
    return [rule for rule in RULE_ORDER if failed[rule]]


# ---------- tests ----------

def test_short_password_is_too_short():
    assert check_password("abc") == ["too_short"]


def test_good_password_has_no_problems():
    assert check_password("correct horse battery") == []


@pytest.mark.parametrize(("length", "expected"), [
    (11, ["too_short"]), (12, []), (64, []), (65, ["too_long"]),
])
def test_length_limits(length, expected):
    assert check_password(("abc" * 30)[:length]) == expected


@pytest.mark.parametrize("password", [" leading space ok", "trailing space ok ", "tab at the end\t"])
def test_whitespace_at_either_edge(password):
    assert check_password(password) == ["edge_whitespace"]


def test_space_inside_is_fine():
    assert check_password("inner space ok") == []


@pytest.mark.parametrize(("password", "expected"), [
    ("abcaaabcdefg", []),             # three in a row is allowed
    ("abcaaaabcdefg", ["repeated"]),  # four is not
])
def test_repeated_characters(password, expected):
    assert check_password(password) == expected


@pytest.mark.parametrize(("username", "expected"), [
    ("Alice", ["contains_username"]),  # case-insensitive
    ("al", []),                        # too short to count
    ("", []),
    ("bob", []),
])
def test_username_inside_password(username, expected):
    assert check_password("my-ALICE-secret", username) == expected


def test_common_passwords_ignore_case():
    assert check_password("PassWord1234") == ["common"]


def test_all_problems_are_reported_in_rule_order():
    assert check_password(" ann", username="ann") == ["too_short", "edge_whitespace", "contains_username"]
    assert check_password("zzzzbobsecret", username="bob") == ["repeated", "contains_username"]
