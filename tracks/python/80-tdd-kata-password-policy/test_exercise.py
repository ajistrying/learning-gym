"""Grades BOTH halves of exercise.py.

1. Your implementation: check_password must pass the hidden spec tests below.
2. Your tests: run in a temp dir with a conftest.py that swaps `exercise.check_password` for
   (a) nothing (your own implementation), (b) the reference implementation, (c) each mutant.
   They must pass on (a) and (b) and fail on every (c).
"""
import ast
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

import exercise

HERE = Path(__file__).parent
SRC = Path(os.environ.get("GYM_SRC", HERE))  # mutants live in the track, not your workspace
MIN_TESTS = 6
MUTANTS = {
    "m1": "the minimum length",
    "m2": "the maximum length",
    "m3": "whitespace",
    "m4": "repeated characters",
    "m5": "the username rule",
    "m6": "the username rule",
    "m7": "common passwords",
    "m8": "reporting several problems",
    "m9": "reporting several problems",
}

# ---------- part 1: your implementation against the spec ----------

LONG = "Abc-defg-hij"  # 12 chars, no problems


@pytest.mark.parametrize(("password", "username", "expected"), [
    (LONG, "", []),
    (LONG[:11], "", ["too_short"]),
    ("", "", ["too_short"]),
    ("x1y2" * 16, "", []),
    ("x1y2" * 16 + "z", "", ["too_long"]),
    (" " + LONG, "", ["edge_whitespace"]),
    (LONG + "\n", "", ["edge_whitespace"]),
    ("Abc defg hij", "", []),
    ("Abc-dddefg-hij", "", []),
    ("Abc-ddddefg-hij", "", ["repeated"]),
    ("Abc-\n\n\n\nefg-hij", "", ["repeated"]),
    ("hello-JOHN-doe!", "john", ["contains_username"]),
    ("hello-john-doe!", "JoHn", ["contains_username"]),
    ("hello-jo-doe!!", "jo", []),
    ("hello-john-doe!", "mary", []),
    ("LetMeIn12345", "", ["common"]),
    ("123456789012", "", ["common"]),
    ("password12345", "", []),
    ("    ", "", ["too_short", "edge_whitespace", "repeated"]),
    (" aaaa-bob", "bob", ["too_short", "edge_whitespace", "repeated", "contains_username"]),
    ("x" * 70 + "sam ", "sam", ["too_long", "edge_whitespace", "repeated", "contains_username"]),
    ("qwertyuiop12", "qwe", ["contains_username", "common"]),
])
def test_your_implementation_meets_the_spec(password, username, expected):
    try:
        got = exercise.check_password(password, username)
    except NotImplementedError:
        pytest.fail("check_password is not implemented yet", pytrace=False)
    assert got == expected, f"check_password({password!r}, {username!r})"


# ---------- part 2: your tests, by mutation ----------

CONFTEST = '''
import pytest
import exercise
try:
    import target
except ImportError:
    target = None


@pytest.fixture(autouse=True)
def _swap_implementation(monkeypatch):
    if target is not None:
        monkeypatch.setattr(exercise, "check_password", target.check_password)
'''


def run_suite(target: Path | None) -> tuple[int | None, str]:
    """Run exercise.py's tests with check_password swapped for `target` (None = your own)."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / "exercise.py", Path(tmp) / "exercise.py")
        (Path(tmp) / "conftest.py").write_text(CONFTEST)
        if target:
            shutil.copy(target, Path(tmp) / "target.py")
        try:
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header",
                                "--color=no", "--rootdir", tmp, "exercise.py"],
                               cwd=tmp, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return None, "timed out after 30s"
        return r.returncode, (r.stdout + r.stderr).strip()


@pytest.fixture(scope="module")
def runs():
    targets = {"yours": None, "reference": SRC / "mutants" / "reference.py",
               **{m: SRC / "mutants" / f"{m}.py" for m in MUTANTS}}
    with ThreadPoolExecutor(len(targets)) as pool:
        return dict(zip(targets, pool.map(run_suite, targets.values())))


def test_your_tests_pass_on_your_implementation(runs):
    code, out = runs["yours"]
    if code != 0:
        pytest.fail(f"Your tests must pass against your own check_password (pytest exit {code}):\n{out[-3000:]}",
                    pytrace=False)


def test_your_tests_pass_on_the_reference(runs):
    code, out = runs["reference"]
    if code != 0:
        pytest.fail("Your tests fail on the reference implementation, so they expect something the spec doesn't "
                    f"promise, or they don't call check_password by name (pytest exit {code}):\n{out[-3000:]}",
                    pytrace=False)


def test_your_tests_catch_every_mutant(runs):
    if runs["reference"][0] != 0:
        pytest.skip("fix the failing tests first")
    survived, broken = [], []
    for i, (m, area) in enumerate(MUTANTS.items(), 1):
        code, out = runs[m]
        if code == 0:
            survived.append(f"  mutant {i} survived (area: {area})")
        elif code != 1:  # 1 = tests failed (caught). Anything else = crash/timeout/no tests.
            broken.append(f"  mutant {i}: pytest exit {code}, not a clean test failure:\n{out[-800:]}")
    caught = len(MUTANTS) - len(survived) - len(broken)
    if survived or broken:
        pytest.fail(f"Caught {caught}/{len(MUTANTS)} mutants. Add tests that would fail on these:\n"
                    + "\n".join(survived + broken), pytrace=False)


def test_you_wrote_enough_tests():
    tree = ast.parse((HERE / "exercise.py").read_text())
    names = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    if len(names) < MIN_TESTS:
        pytest.fail(f"exercise.py has {len(names)} test_* functions; write at least {MIN_TESTS}.", pytrace=False)
