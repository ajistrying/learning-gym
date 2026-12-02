import pytest

from exercise import count_calls, retry, timed


def test_count_calls_preserves_metadata():
    @count_calls
    def greet(name):
        """Say hi."""
        return f"hi {name}"

    assert greet("a") == "hi a" and greet(name="b") == "hi b"
    assert greet.calls == 2
    assert greet.__name__ == "greet" and greet.__doc__ == "Say hi."
    assert greet.__wrapped__("c") == "hi c"


def flaky(fail_times, exc=ConnectionError):
    state = {"n": 0}

    def f():
        state["n"] += 1
        if state["n"] <= fail_times:
            raise exc(f"attempt {state['n']}")
        return "ok"
    return f, state


def test_retry_succeeds_and_sleeps_between_attempts():
    slept = []
    f, state = flaky(2)
    wrapped = retry(times=3, delay=0.5, sleep=slept.append)(f)
    assert wrapped() == "ok"
    assert state["n"] == 3 and slept == [0.5, 0.5]
    assert wrapped.__name__ == "f"


def test_retry_gives_up_with_last_error():
    slept = []
    f, state = flaky(10)
    wrapped = retry(times=3, exceptions=(ConnectionError,), sleep=slept.append)(f)
    with pytest.raises(ConnectionError, match="attempt 3"):
        wrapped()
    assert state["n"] == 3 and len(slept) == 2


def test_retry_ignores_other_exceptions():
    f, state = flaky(5, exc=KeyError)
    with pytest.raises(KeyError):
        retry(times=3, exceptions=(ConnectionError,), sleep=lambda s: None)(f)()
    assert state["n"] == 1


def test_retry_validates_times():
    with pytest.raises(ValueError):
        retry(times=0)


def test_timed():
    reports = []
    ticks = iter([1.0, 1.25, 5.0, 7.0])

    @timed(lambda name, t: reports.append((name, t)), clock=lambda: next(ticks))
    def work(x):
        if x < 0:
            raise ValueError
        return x * 2

    assert work(4) == 8
    with pytest.raises(ValueError):
        work(-1)
    assert reports == [("work", 0.25), ("work", 2.0)]
    assert work.__name__ == "work"
