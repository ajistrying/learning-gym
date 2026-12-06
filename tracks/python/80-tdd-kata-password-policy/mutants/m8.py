"""Answer key used by the grader (as the reference implementation and the base of each mutant).
Opening it skips the kata: write yours test-first from lesson.md instead."""
import re

COMMON_PASSWORDS = {"password1234", "qwertyuiop12", "letmein12345", "123456789012"}


def check_password(password: str, username: str = "") -> list[str]:
    problems = []
    if len(password) < 12:
        problems.append("too_short")
    if len(password) > 64:
        problems.append("too_long")
    if password and (password[0].isspace() or password[-1].isspace()):
        problems.append("edge_whitespace")
    if re.search(r"(.)\1{3}", password, re.DOTALL):
        problems.append("repeated")
    if len(username) >= 3 and username.lower() in password.lower():
        problems.append("contains_username")
    if password.lower() in COMMON_PASSWORDS:
        problems.append("common")
    return sorted(problems)
