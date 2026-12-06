"""Grades YOUR review (REVIEW in exercise.py) against the issues planted in pr.py.

The answer key lives in the track (reference/issues.toml, found via GYM_SRC), not in your workspace,
so a failure names only a vague area, never a line. Rules:
  - every planted blocker must be found: a comment on a line inside it, at severity >= its minimum;
  - at least 70% of the other planted issues must be found the same way;
  - at most N comments may point at lines with no planted issue (N = number of planted issues),
    so commenting on every line fails;
  - every comment needs a real note (15+ characters) and a valid line and severity.
"""
import hashlib
import math
import os
import tomllib
from pathlib import Path

import pytest

from review import SEVERITIES, Comment

HERE = Path(__file__).parent
SRC = Path(os.environ.get("GYM_SRC", HERE))
KEY = tomllib.loads((SRC / "reference" / "issues.toml").read_text())
ISSUES = KEY["issue"]
PR = HERE / "pr.py"
RANK = {s: i for i, s in enumerate(SEVERITIES)}
MIN_NOTE = 15
SHARE_OF_OTHERS = 0.7


def review() -> list:
    from exercise import REVIEW
    return list(REVIEW)


def in_range(c: Comment, issue: dict) -> bool:
    spans = issue["lines"]  # [first, last] or [[first, last], ...] when the issue shows in several places
    spans = [spans] if isinstance(spans[0], int) else spans
    return any(first <= c.line <= last for first, last in spans)


def found(issue: dict, comments: list[Comment]) -> bool:
    return any(in_range(c, issue) and RANK[c.severity] >= RANK[issue["severity"]] for c in comments)


def describe_miss(issue: dict, comments: list[Comment]) -> str:
    near = [c.severity for c in comments if in_range(c, issue)]
    msg = f"  - area: {issue['area']}"
    if near:  # right place, severity too low: say so, that is the calibration lesson
        msg += f" (you commented there as {'/'.join(near)}; it is at least {issue['severity']})"
    return msg


def test_pr_file_is_unchanged():
    # Author-side guard too: the answer key's line ranges are only valid for this exact pr.py.
    digest = hashlib.sha256(PR.read_bytes()).hexdigest()
    if digest != KEY["pr_sha256"]:
        pytest.fail("pr.py differs from the version the answer key was written for. It is read-only: "
                    "restore it from the track folder (or `gym reset`, after saving your REVIEW).", pytrace=False)


def test_review_is_well_formed():
    n_lines = len(PR.read_text().splitlines())
    problems = []
    for i, c in enumerate(review()):
        where = f"REVIEW[{i}]"
        if not isinstance(c, Comment):
            problems.append(f"{where} is {type(c).__name__}, expected review.Comment")
            continue
        if not isinstance(c.line, int) or not 1 <= c.line <= n_lines:
            problems.append(f"{where}: line {c.line!r} is not a line of pr.py (1..{n_lines})")
        if c.severity not in RANK:
            problems.append(f"{where}: severity {c.severity!r} is not one of {', '.join(SEVERITIES)}")
        if not isinstance(c.note, str) or len(c.note.strip()) < MIN_NOTE:
            problems.append(f"{where}: the note is too short; say what is wrong, why, and the fix")
    if problems:
        pytest.fail("\n".join(problems), pytrace=False)


def test_every_blocker_is_found():
    comments = review()
    missed = [describe_miss(i, comments) for i in ISSUES if i["severity"] == "blocker" and not found(i, comments)]
    if missed:
        total = sum(i["severity"] == "blocker" for i in ISSUES)
        pytest.fail(f"Missed {len(missed)} of {total} blocker(s). A reviewer must stop these from merging:\n"
                    + "\n".join(missed), pytrace=False)


def test_most_other_issues_are_found():
    comments = review()
    others = [i for i in ISSUES if i["severity"] != "blocker"]
    need = math.ceil(SHARE_OF_OTHERS * len(others))
    missed = [i for i in others if not found(i, comments)]
    if len(others) - len(missed) < need:
        pytest.fail(f"Found {len(others) - len(missed)} of {len(others)} non-blocker issues; need {need}. "
                    "Not yet found:\n" + "\n".join(describe_miss(i, comments) for i in missed), pytrace=False)


def test_noise_is_limited():
    comments = review()
    noise = sum(not any(in_range(c, i) for i in ISSUES) for c in comments)
    limit = KEY.get("noise_limit", len(ISSUES))
    if noise > limit:
        pytest.fail(f"{noise} comments point at lines with no planted issue (limit {limit}). A review that "
                    "flags everything gets ignored: keep the comments you can defend, cut the rest.",
                    pytrace=False)
