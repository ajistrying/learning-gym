import dataclasses

import pytest

from exercise import Release, Ticket, Version, sort_releases


# ---- Version: hand-written ordering ----

def test_numeric_not_lexicographic():
    assert Version("1.10.0") > Version("1.9.3")
    assert Version("2.0") > Version("1.99.99")
    assert Version("1.2.3") <= Version("1.2.3") and Version("1.2.3") >= Version("1.2.3")


def test_missing_patch_is_zero():
    assert Version("1.2") == Version("1.2.0")
    assert hash(Version("1.2")) == hash(Version("1.2.0"))
    assert len({Version("1.2"), Version("1.2.0")}) == 1
    assert Version("1.2").release == (1, 2, 0) and Version("1.2").pre is None


def test_prereleases_sort_before_the_release():
    rc1, rc2, final = Version("1.0.0-rc1"), Version("1.0.0-rc2"), Version("1.0.0")
    assert rc1 < rc2 < final
    assert rc1.pre == "rc1"
    assert Version("1.0.0-rc1") != Version("1.0.0")
    assert Version("0.9.9") < rc1


def test_sorting_and_max_use_your_ordering():
    texts = ["1.10.0", "1.2.0", "1.2.0-beta", "0.9", "1.9.12"]
    assert [str(v) for v in sorted(map(Version, texts))] == ["0.9.0", "1.2.0-beta", "1.2.0", "1.9.12", "1.10.0"]
    assert str(max(map(Version, texts))) == "1.10.0"


def test_comparing_with_other_types():
    v = Version("1.0")
    assert v != "1.0.0"
    assert v.__lt__("2.0") is NotImplemented
    with pytest.raises(TypeError):
        v < "2.0"


def test_invalid_versions():
    for bad in ["", "1", "1.x", "1.2.3.4", "1.2-", "v1.2"]:
        with pytest.raises(ValueError):
            Version(bad)


def test_str_and_repr():
    assert str(Version("1.2-rc1")) == "1.2.0-rc1"
    assert repr(Version("3.1")) == "Version('3.1.0')"


# ---- Ticket: generated ordering ----

def test_tickets_sort_by_priority_then_creation():
    tickets = [Ticket(2, 10, "b"), Ticket(1, 30, "c"), Ticket(1, 20, "a"), Ticket(3, 1, "z")]
    assert [t.title for t in sorted(tickets)] == ["a", "c", "b", "z"]


def test_title_is_ignored_by_comparisons():
    assert Ticket(1, 5, "one title") == Ticket(1, 5, "another")
    assert not Ticket(1, 5, "a") < Ticket(1, 5, "b")
    assert hash(Ticket(1, 5, "x")) == hash(Ticket(1, 5, "y"))
    with pytest.raises(dataclasses.FrozenInstanceError):
        Ticket(1, 5, "x").priority = 0


# ---- multi-key sort with mixed directions ----

def test_sort_releases_newest_first_then_by_name():
    rs = [Release("web", Version("1.2"), 10), Release("api", Version("2.0"), 5),
          Release("cli", Version("1.2.0"), 99), Release("app", Version("1.2.0"), 1),
          Release("sdk", Version("2.0.0-rc1"), 7)]
    result = sort_releases(rs)
    assert [r.name for r in result] == ["api", "sdk", "app", "cli", "web"]
    assert [r.name for r in rs] == ["web", "api", "cli", "app", "sdk"]  # input untouched
