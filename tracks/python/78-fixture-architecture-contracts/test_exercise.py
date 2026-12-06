"""Grades YOUR tests in exercise.py: they must pass on impl.py and fail on every planted mutant."""
import ast
import os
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
    "m1": "looking users up by email",
    "m2": "listing active users",
    "m3": "listing active users",
    "m4": "adding a second user",
    "m5": "deactivating users",
    "m6": "what add stores",
    "m7": "deactivating users",
    "m8": "reading a user back",
}


def run_suite(impl: Path) -> tuple[int | None, str]:
    """Run exercise.py's tests in an isolated temp dir with `impl` copied in as impl.py."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / "exercise.py", Path(tmp) / "exercise.py")
        shutil.copy(impl, Path(tmp) / "impl.py")
        try:
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header",
                                "--color=no", "--rootdir", tmp, "exercise.py"],
                               cwd=tmp, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return None, "timed out after 30s"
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


def _fixtures(tree) -> dict[str, dict]:
    """Map fixture name -> its @pytest.fixture(...) keyword arguments (as source text)."""
    found = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef):
            for d in n.decorator_list:
                call = d if isinstance(d, ast.Call) else None
                target = call.func if call else d
                if ast.unparse(target) in ("pytest.fixture", "fixture"):
                    found[n.name] = {k.arg: ast.unparse(k.value) for k in (call.keywords if call else [])}
    return found


def test_fixture_architecture():
    fx = _fixtures(ast.parse((HERE / "exercise.py").read_text()))
    problems = []
    if not any(kw.get("scope", "").strip("'\"") in ("module", "session") for kw in fx.values()):
        problems.append("no fixture with scope=\"module\" or scope=\"session\" (share the connection)")
    if not any("params" in kw for kw in fx.values()):
        problems.append("no parametrized fixture (params=[...]) running tests against both implementations")
    if "make_user" not in fx:
        problems.append("no factory fixture named make_user")
    if problems:
        pytest.fail("Fixture architecture:\n  " + "\n  ".join(problems), pytrace=False)
