import datetime as dt

import gym


def test_spaced_repetition_schedule(tmp_path, monkeypatch):
    monkeypatch.setattr(gym, "DB_PATH", tmp_path / "p.db")
    today = dt.date.today()
    assert gym.record("x", passed=False) == 0           # a failure just counts the attempt
    assert gym.record("x", passed=True) == 1            # first solve -> review tomorrow
    assert gym.record("x", passed=True) == 1            # re-passing before due doesn't advance
    with gym.db() as c:                                 # pretend the review came due
        c.execute("update progress set due=? where id='x'", (today.isoformat(),))
    assert gym.record("x", passed=True) == 3
    step, due, attempts, solved = gym.progress()["x"]
    assert (step, attempts, solved) == (2, 4, today.isoformat())


def test_validate_reference_exercises():
    for ex in gym.exercises("python")[:1]:
        assert gym.validate_pytest(ex) == []
