import pytest
from langgraph.errors import GraphRecursionError

from exercise import run, should_continue, step


def test_step_and_router():
    assert step({"n": 6, "steps": 0, "path": [6], "max_steps": None}) == {"n": 3, "steps": 1, "path": [3]}
    assert step({"n": 3, "steps": 1, "path": [], "max_steps": None})["n"] == 10
    assert should_continue({"n": 1, "steps": 0, "path": [], "max_steps": None}) == "done"
    assert should_continue({"n": 5, "steps": 3, "path": [], "max_steps": 3}) == "done"
    assert should_continue({"n": 5, "steps": 3, "path": [], "max_steps": None}) == "step"
    assert should_continue({"n": 5, "steps": 0, "path": [], "max_steps": 0}) == "done"


def test_loop_until_one():
    out = run(6)
    assert out["path"] == [6, 3, 10, 5, 16, 8, 4, 2, 1]
    assert out["steps"] == 8 and out["n"] == 1


def test_start_can_route_straight_to_end():
    assert run(1) == {"n": 1, "steps": 0, "path": [1], "max_steps": None}


def test_recursion_limit_is_a_crash_barrier():
    with pytest.raises(GraphRecursionError):
        run(27)
    assert run(27, recursion_limit=200)["steps"] == 111


def test_max_steps_is_a_clean_exit():
    out = run(27, max_steps=10)
    assert out["steps"] == 10 and out["n"] != 1 and len(out["path"]) == 11
