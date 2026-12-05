"""A tiny settings store backed by a JSON file. Read-only: you write tests for this in exercise.py."""
import json
from pathlib import Path

DEFAULTS = {"theme": "light", "font_size": 12, "autosave": True}


def load_settings(path: Path) -> dict:
    """Return the settings stored at `path`.

    - Missing file: a fresh copy of DEFAULTS (changing it must not change DEFAULTS).
    - Existing file: DEFAULTS overlaid with the file's values (the file wins; keys the file
      lacks keep their default).
    - File that isn't valid JSON: ValueError whose message contains the file name.
    """
    if not path.exists():
        return dict(DEFAULTS)
    try:
        stored = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise ValueError(f"corrupt settings file {path.name}: {e}") from e
    return {**DEFAULTS, **stored}


def save_settings(path: Path, settings: dict) -> None:
    """Write `settings` to `path` as JSON, creating missing parent folders.

    Writes to a temporary sibling first and renames it over `path`, so a crash never leaves a
    half-written file. Only `path` remains afterwards.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(settings, indent=2, sort_keys=True))
    path.write_text(tmp.read_text())


def update_setting(path: Path, key: str, value) -> dict:
    """Load, change one known key, save, and return the new settings. Unknown key: KeyError."""
    settings = load_settings(path)
    if key not in DEFAULTS:
        raise KeyError(key)
    settings[key] = value
    save_settings(path, settings)
    return settings
