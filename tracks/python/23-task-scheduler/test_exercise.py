import pytest

from exercise import DeadLetter, Scheduler


class FakeClock:
    def __init__(self, now: float = 0.0):
        self.now = now

    def __call__(self) -> float:
        return self.now


def noop():
    pass


class Flaky:
    """Fails the first `failures` calls, then succeeds."""

    def __init__(self, failures: int):
        self.failures = failures
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise RuntimeError(f"boom {self.calls}")


def test_nothing_due():
    clock = FakeClock()
    s = Scheduler(clock)
    assert s.tick() == []
    s.schedule("later", noop, run_at=5)
    assert s.tick() == []
    assert s.pending() == 1


def test_runs_due_tasks_once():
    clock = FakeClock()
    s = Scheduler(clock)
    calls = []
    s.schedule("a", lambda: calls.append("a"), run_at=0)
    s.schedule("b", lambda: calls.append("b"), run_at=10)
    assert s.tick() == ["a"]
    assert s.tick() == []
    clock.now = 10                     # run_at <= now is due
    assert s.tick() == ["b"]
    assert calls == ["a", "b"] and s.pending() == 0


def test_priority_then_fifo_regardless_of_run_at():
    clock = FakeClock()
    s = Scheduler(clock)
    s.schedule("low-early", noop, run_at=1, priority=0)
    s.schedule("high", noop, run_at=3, priority=5)
    s.schedule("mid-1", noop, run_at=2, priority=1)
    s.schedule("mid-2", noop, run_at=1, priority=1)
    s.schedule("not-yet", noop, run_at=4, priority=99)
    clock.now = 3
    assert s.tick() == ["high", "mid-1", "mid-2", "low-early"]


def test_failure_does_not_stop_other_tasks():
    clock = FakeClock()
    s = Scheduler(clock)
    ran = []

    def bad():
        raise ValueError("nope")

    s.schedule("bad", bad, run_at=0, priority=1)
    s.schedule("good", lambda: ran.append("good"), run_at=0)
    assert s.tick() == ["bad", "good"]
    assert ran == ["good"]


def test_exponential_backoff_then_success():
    clock = FakeClock(100)
    s = Scheduler(clock, max_attempts=4, base_delay=1.0)
    job = Flaky(failures=3)
    s.schedule("job", job, run_at=100)
    assert s.tick() == ["job"]         # fail 1 -> retry at 101
    clock.now = 100.5
    assert s.tick() == []
    clock.now = 101
    assert s.tick() == ["job"]         # fail 2 -> retry at 103
    clock.now = 102.5
    assert s.tick() == []
    clock.now = 103
    assert s.tick() == ["job"]         # fail 3 -> retry at 107
    clock.now = 106.5
    assert s.tick() == []
    clock.now = 107
    assert s.tick() == ["job"]         # succeeds
    assert job.calls == 4 and s.dead_letters == [] and s.pending() == 0


def test_backoff_is_from_the_tick_time_not_run_at():
    clock = FakeClock()
    s = Scheduler(clock, base_delay=2.0)
    job = Flaky(failures=1)
    s.schedule("job", job, run_at=0)
    clock.now = 50                     # ticked late
    s.tick()                           # retry at 50 + 2
    clock.now = 51.5
    assert s.tick() == []
    clock.now = 52
    assert s.tick() == ["job"]


def test_dead_letter_after_max_attempts():
    clock = FakeClock()
    s = Scheduler(clock, max_attempts=2)
    job = Flaky(failures=99)
    s.schedule("doomed", job, run_at=0)
    s.tick()
    clock.now = 1
    assert s.tick() == ["doomed"]
    assert len(s.dead_letters) == 1
    dead = s.dead_letters[0]
    assert isinstance(dead, DeadLetter)
    assert (dead.name, dead.attempts) == ("doomed", 2)
    assert isinstance(dead.error, RuntimeError) and str(dead.error) == "boom 2"
    clock.now = 1_000
    assert s.tick() == [] and s.pending() == 0 and job.calls == 2


def test_max_attempts_one_means_no_retry():
    clock = FakeClock()
    s = Scheduler(clock, max_attempts=1)
    s.schedule("once", Flaky(failures=1), run_at=0)
    s.tick()
    assert [d.attempts for d in s.dead_letters] == [1]
    assert s.pending() == 0


def test_retry_is_requeued_behind_existing_same_priority_tasks():
    clock = FakeClock()
    s = Scheduler(clock)
    s.schedule("flaky", Flaky(failures=1), run_at=0)
    s.schedule("other", noop, run_at=1)
    s.tick()                           # flaky fails, retry at 1, queued after "other"
    clock.now = 1
    assert s.tick() == ["other", "flaky"]


@pytest.mark.parametrize("kwargs", [{"max_attempts": 0}, {"base_delay": 0}, {"base_delay": -1}])
def test_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        Scheduler(FakeClock(), **kwargs)
