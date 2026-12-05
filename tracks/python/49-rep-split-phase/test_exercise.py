import ast
import dataclasses
import inspect
import json
import textwrap

import exercise

LOG = [
    "GET / 200 120 Mozilla",
    "GET /pricing 200 340 Mozilla",
    "GET / 200 80 Safari",
    "GET / 503 900 Googlebot",          # bots are ignored entirely
    "POST /signup 500 1500 Mozilla",
    "garbage line",                     # malformed: skipped, not counted
    "GET /pricing 200 95 Mozilla",
    "GET /docs 200 40 AhrefsBot",
]

# ---- characterization: the text report must not change ----

def test_report():
    assert exercise.traffic_report(LOG) == (
        "path              hits   slowest\n"
        "/                    2     120ms\n"
        "/pricing             2     340ms\n"
        "/signup              1    1500ms\n"
        "5xx: 1  bots ignored: 2"
    )


def test_empty_log():
    assert exercise.traffic_report([]) == "path              hits   slowest\n5xx: 0  bots ignored: 0"


# ---- structure: three phases, each usable alone ----

def test_parse_phase():
    hits = exercise.parse_hits(["GET / 200 120 Mozilla", "bad", "POST /x 500 7 curl"])
    assert dataclasses.is_dataclass(exercise.Hit)
    assert hits == [exercise.Hit("GET", "/", 200, 120, "Mozilla"), exercise.Hit("POST", "/x", 500, 7, "curl")]


def test_summarize_phase():
    hits = [exercise.Hit("GET", "/", 200, 120, "Mozilla"), exercise.Hit("GET", "/", 502, 300, "Mozilla"),
            exercise.Hit("GET", "/a", 200, 5, "SomeBot")]
    assert exercise.summarize(hits) == {"paths": {"/": (2, 300)}, "errors": 1, "bots": 1}


def test_render_phase_needs_no_log_lines():
    summary = {"paths": {"/b": (1, 7), "/a": (3, 50)}, "errors": 0, "bots": 4}
    assert exercise.render_report(summary) == (
        "path              hits   slowest\n"
        "/a                   3      50ms\n"
        "/b                   1       7ms\n"
        "5xx: 0  bots ignored: 4"
    )


def test_traffic_report_only_composes_the_phases():
    tree = ast.parse(textwrap.dedent(inspect.getsource(exercise.traffic_report)))
    loops = [n for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While, ast.comprehension))]
    assert not loops, "traffic_report should only call parse_hits, summarize and render_report"
    called = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert {"parse_hits", "summarize", "render_report"} <= called


def test_render_report_does_not_parse():
    tree = ast.parse(textwrap.dedent(inspect.getsource(exercise.render_report)))
    calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert "split" not in calls, "parsing belongs in parse_hits"


# ---- new requirement: the same numbers as JSON ----

def test_traffic_json():
    assert json.loads(exercise.traffic_json(LOG)) == {
        "paths": {"/": [2, 120], "/pricing": [2, 340], "/signup": [1, 1500]}, "errors": 1, "bots": 2}
