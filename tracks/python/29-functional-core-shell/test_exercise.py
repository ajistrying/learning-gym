import builtins
import dataclasses
import inspect
from datetime import datetime
from pathlib import Path

import pytest

import exercise

LOG = """\
2026-03-14T09:00:01 GET /api/orders 200 120ms
2026-03-14T09:00:02 GET /api/users 500 80ms
this line is garbage
2026-03-14T09:00:03 POST /api/orders 201 950ms
2026-03-14T09:00:04 GET /health 200 abcms
2026-03-14T09:00:05 GET /api/users 503 950ms
2026-03-14T09:00:06 GET /api/orders 200 30ms
2026-03-14T09:00:07 GET /api/orders 404 15ms
"""
BODY = """\
Requests: 6
Server errors: 2 (33.3%)
Slowest: /api/orders (950ms)
"""
NOW = datetime(2026, 3, 14, 9, 30)


# ---- characterization of the whole script (passes on the legacy code) ----

def test_script_end_to_end(tmp_path, capsys):
    log, report = tmp_path / "access.log", tmp_path / "report.txt"
    log.write_text(LOG)
    exercise.main(log, report)
    first, rest = report.read_text().split("\n", 1)
    assert first.startswith("Report generated ") and rest == BODY
    assert capsys.readouterr().out == "ALERT: server error rate 33.3% exceeds 5%\n"


def test_script_no_alert_under_threshold(tmp_path, capsys):
    log, report = tmp_path / "access.log", tmp_path / "report.txt"
    log.write_text(LOG)
    exercise.main(log, report, 50)
    assert capsys.readouterr().out == ""


# ---- the shell takes the clock as a dependency ----

def test_shell_uses_injected_clock(tmp_path, capsys):
    log, report = tmp_path / "access.log", tmp_path / "report.txt"
    log.write_text(LOG)
    exercise.main(log, report, clock=lambda: NOW)
    assert report.read_text() == "Report generated 2026-03-14 09:30\n" + BODY


def test_shell_is_thin():
    lines = [line for line in inspect.getsource(exercise.main).splitlines() if line.strip()]
    assert len(lines) <= 10, "main should only read, call the core, and write"


# ---- functional core: pure, so tests need no files, no clock, no capsys ----

@pytest.fixture
def no_io(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("the functional core must not do I/O")
    for target, name in [(builtins, "open"), (builtins, "print"), (Path, "read_text"), (Path, "write_text")]:
        monkeypatch.setattr(target, name, boom)


def test_parse_line(no_io):
    assert exercise.parse_line("2026-03-14T09:00:01 GET /a 200 120ms") == exercise.Request("/a", 200, 120)
    assert exercise.parse_line("garbage") is None
    assert exercise.parse_line("t GET /a 200 abcms") is None
    assert exercise.parse_line("t GET /a 200 120") is None


def test_request_and_summary_are_frozen(no_io):
    with pytest.raises(dataclasses.FrozenInstanceError):
        exercise.Request("/a", 200, 1).ms = 2
    with pytest.raises(dataclasses.FrozenInstanceError):
        exercise.Summary(0, 0, None).total = 1


def test_summarize(no_io):
    reqs = [exercise.Request("/a", 200, 10), exercise.Request("/b", 500, 40),
            exercise.Request("/c", 502, 40), exercise.Request("/d", 404, 5)]
    assert exercise.summarize(reqs) == exercise.Summary(total=4, errors=2, slowest=("/b", 40))
    assert exercise.summarize([]) == exercise.Summary(0, 0, None)


def test_render_report(no_io):
    s = exercise.Summary(total=4, errors=1, slowest=("/b", 40))
    assert exercise.render_report(s, NOW) == (
        "Report generated 2026-03-14 09:30\nRequests: 4\nServer errors: 1 (25.0%)\nSlowest: /b (40ms)\n")
    assert exercise.render_report(exercise.Summary(0, 0, None), NOW).endswith(
        "Requests: 0\nServer errors: 0 (0.0%)\nSlowest: -\n")


def test_alerts(no_io):
    s = exercise.Summary(total=4, errors=1, slowest=None)   # 25%
    assert exercise.alerts(s, 25) == []                      # strictly greater than the threshold
    assert exercise.alerts(s, 5) == ["ALERT: server error rate 25.0% exceeds 5%"]
    assert exercise.alerts(exercise.Summary(0, 0, None), 0) == []
