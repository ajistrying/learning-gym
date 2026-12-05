# Writing tests: fixtures and tmp_path

**Why this exists.** Code that reads and writes files is where test suites usually get sloppy:
tests write into the repo, depend on each other's leftovers, or mock `open` so thoroughly that
nothing real is tested. pytest gives you a better default: a real, throwaway folder per test.

**First principles**
- A **fixture** is a function decorated with `@pytest.fixture`. A test asks for it by naming it as
  a parameter; pytest calls the fixture and passes in the result. Fixtures can ask for other
  fixtures, so setup composes.
- Default scope is per test: each test gets a fresh value, which keeps tests independent.
- `tmp_path` is a built-in fixture: a `pathlib.Path` to a new empty directory, unique per test.
  Use real files there instead of mocking the filesystem.
- With `yield` instead of `return`, the code after `yield` is teardown (you won't need it here,
  since pytest cleans up `tmp_path` for you).
- Test the *promises*, not only the return value: what is on disk afterwards, whether a returned
  object is safe to change, what happens with missing or damaged files.

## Your task (`exercise.py`)
`impl.py` (read-only) is a settings store: `load_settings`, `save_settings`, `update_setting`,
plus `DEFAULTS`. Its docstrings are the spec. Write at least 5 tests that cover:
1. loading when there is no file, a file with only some keys, and a file that isn't valid JSON;
2. saving: round trip, folders that don't exist yet, and what is left on disk afterwards;
3. `update_setting`: the change survives a reload, other values are kept, unknown keys are rejected.

Use `tmp_path` everywhere and at least one fixture of your own. `gym check` runs your tests
against `impl.py` and against several buggy variants, and tells you which variants survived.
