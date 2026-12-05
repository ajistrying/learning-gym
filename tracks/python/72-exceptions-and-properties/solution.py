import random

import pytest

from impl import format_duration, parse_duration


@pytest.mark.parametrize(("seconds", "text"), [
    (0, "0s"),
    (1, "1s"),
    (59, "59s"),
    (60, "1m"),
    (90, "1m30s"),
    (3600, "1h"),
    (3601, "1h1s"),       # zero minutes in the middle are left out
    (3660, "1h1m"),
    (3700, "1h1m40s"),    # minutes stay below 60
    (90061, "25h1m1s"),   # hours don't roll over into days
])
def test_format_examples(seconds, text):
    assert format_duration(seconds) == text


@pytest.mark.parametrize(("text", "seconds"), [("45s", 45), ("90m", 5400), ("2h5s", 7205), ("0s", 0)])
def test_parse_examples(text, seconds):
    assert parse_duration(text) == seconds


@pytest.mark.parametrize("seconds", [-1, -3600])
def test_format_rejects_negative(seconds):
    with pytest.raises(ValueError, match="non-negative"):
        format_duration(seconds)


def test_parse_rejects_empty_with_its_own_message():
    with pytest.raises(ValueError, match="^empty duration$"):
        parse_duration("")


@pytest.mark.parametrize("text", ["1x", "h", "30m1h", "1m2m", "1h 30m", "-5s", " "])
def test_parse_rejects_malformed(text):
    with pytest.raises(ValueError, match="invalid duration"):
        parse_duration(text)


def test_round_trip_property():
    rng = random.Random(1234)
    samples = list(range(0, 4 * 3600)) + [rng.randrange(10**7) for _ in range(2000)]
    for s in samples:
        text = format_duration(s)
        assert parse_duration(text) == s, f"{s} -> {text!r}"
