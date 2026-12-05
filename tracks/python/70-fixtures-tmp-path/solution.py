import json

import pytest

import impl
from impl import DEFAULTS, load_settings, save_settings, update_setting


@pytest.fixture
def path(tmp_path):
    return tmp_path / "settings.json"


@pytest.fixture
def stored(path):
    """A settings file that overrides one default and adds nothing else."""
    path.write_text(json.dumps({"theme": "dark"}))
    return path


def test_missing_file_gives_defaults(path):
    assert load_settings(path) == DEFAULTS


def test_missing_file_result_is_a_copy(path):
    original = dict(DEFAULTS)
    load_settings(path)["theme"] = "neon"
    assert impl.DEFAULTS == original
    assert load_settings(path) == original


def test_stored_values_win_and_missing_keys_default(stored):
    assert load_settings(stored) == {**DEFAULTS, "theme": "dark"}


def test_corrupt_file_raises_with_file_name(path):
    path.write_text("{not json")
    with pytest.raises(ValueError, match="settings.json"):
        load_settings(path)


def test_save_then_load_round_trips(path):
    settings = {**DEFAULTS, "font_size": 16}
    save_settings(path, settings)
    assert load_settings(path) == settings


def test_save_creates_parent_folders_and_leaves_only_the_file(tmp_path):
    target = tmp_path / "a" / "b" / "settings.json"
    save_settings(target, DEFAULTS)
    assert json.loads(target.read_text()) == DEFAULTS
    assert [p.name for p in target.parent.iterdir()] == ["settings.json"]


def test_update_persists_and_keeps_other_values(stored):
    returned = update_setting(stored, "font_size", 20)
    assert returned == {**DEFAULTS, "theme": "dark", "font_size": 20}
    assert load_settings(stored) == returned


def test_update_rejects_unknown_key_and_writes_nothing(path):
    with pytest.raises(KeyError):
        update_setting(path, "colour", "red")
    assert not path.exists()
