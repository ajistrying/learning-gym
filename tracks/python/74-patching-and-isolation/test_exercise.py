"""Grades YOUR tests in exercise.py: they must pass on impl.py and fail on every planted mutant."""
import os
import ast
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SRC = Path(os.environ.get("GYM_SRC", HERE))  # mutants live in the track, not your workspace
MIN_TESTS = 6
# Neutral names + a vague area, so a survivor tells you where to look, not what the bug is.
MUTANTS = {
    "m1": "configuration from the environment",
    "m2": "the API key",
    "m3": "when configuration is read",
    "m4": "cache expiry",
    "m5": "caching several currencies",
    "m6": "how often the network is called",
    "m7": "where the time comes from",
    "m8": "what happens after a failed fetch",
    "m9": "opening hours",
    "m10": "which days the desk is open",
}
# The grader cuts real network access, so a test that forgot to patch fails fast instead of hanging.
CONFTEST = """
import socket


def _blocked(*args, **kwargs):
    raise RuntimeError("real network access is blocked while grading: patch the network call in your test")


socket.getaddrinfo = socket.create_connection = _blocked
"""


def run_suite(impl: Path) -> tuple[int | None, str]:
    """Run exercise.py's tests in an isolated temp dir with `impl` copied in as impl.py."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / "exercise.py", Path(tmp) / "exercise.py")
        shutil.copy(impl, Path(tmp) / "impl.py")
        (Path(tmp) / "conftest.py").write_text(CONFTEST)
        try:
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header",
                                "--color=no", "--rootdir", tmp, "exercise.py"],
                               cwd=tmp, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return None, "timed out after 60s"
        return r.returncode, (r.stdout + r.stderr).strip()


@pytest.fixture(scope="module")
def runs():
    targets = {"correct": HERE / "impl.py", **{m: SRC / "mutants" / f"{m}.py" for m in MUTANTS}}
    with ThreadPoolExecutor(len(targets)) as pool:
        return dict(zip(targets, pool.map(run_suite, targets.values())))


def test_your_tests_pass_on_the_real_impl(runs):
    code, out = runs["correct"]
    if code != 0:
        pytest.fail(f"Your tests must pass against the correct impl.py (pytest exit {code}):\n{out[-3000:]}",
                    pytrace=False)


def test_your_tests_catch_every_mutant(runs):
    if runs["correct"][0] != 0:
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
