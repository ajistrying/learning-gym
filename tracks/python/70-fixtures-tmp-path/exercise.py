"""Write pytest tests for impl.py's settings store (read its docstrings for the spec).

Use the built-in `tmp_path` fixture so every test gets its own empty folder, and write your own
fixture(s) for setup you repeat, e.g. a settings file that already has some values in it.

Behaviours to cover: loading with no file, loading a partial file, loading a corrupt file,
saving (including into folders that don't exist yet, and what's left on disk afterwards), and
update_setting (persists the change, rejects unknown keys).

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
import json

import pytest

import impl
from impl import DEFAULTS, load_settings, save_settings, update_setting


def test_missing_file_gives_defaults(tmp_path):
    assert load_settings(tmp_path / "settings.json") == DEFAULTS


# TODO: a fixture that writes a settings file, and more tests.
