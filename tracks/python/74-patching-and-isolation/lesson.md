# Writing tests: patching and isolation

**Why this exists.** 71 had it easy: every dependency came in through the constructor. Real code
reads `os.environ`, calls `datetime.now()` and fires HTTP requests from inside a function. Tests of
such code pass on your laptop, fail in CI, depend on the day of the week, or quietly hit a real API.
A test is only trustworthy if it controls *every* input, including the hidden ones.

**First principles**
- **Find the hidden inputs first.** Read the code under test and list what it reads that isn't a
  parameter: env vars, the clock, the network, files, randomness. Each needs a seam in the test.
- **`monkeypatch`** (a pytest fixture) changes something for one test and undoes it afterwards:
  `monkeypatch.setenv("X", "1")`, `monkeypatch.delenv("X", raising=False)`,
  `monkeypatch.setattr(module, "name", replacement)`. Clear the env vars you care about too: a test
  that passes only because the CI machine lacks `RATES_API_KEY` isn't testing anything.
- **`unittest.mock.patch("pkg.mod.name", ...)`** does the same as a context manager or decorator,
  and hands you a `MagicMock` to assert on (`assert_called_once_with`, `side_effect`).
- **Patch where it's looked up, not where it's defined.** `impl.py` does
  `from urllib.request import urlopen`, so it holds its own reference: patching
  `urllib.request.urlopen` doesn't affect it, `impl.urlopen` does. Same for `impl.http_get_json` and
  `impl.datetime`. Patch the narrowest seam: the one function that does I/O, not `socket`.
- **Block the network by default.** An `autouse=True` fixture that replaces the I/O function with one
  that raises means a forgotten patch fails loudly instead of calling production.
- **Time: inject when you can, patch when you must.** A `clock` parameter (like 71's) lets a test
  set the time to the exact boundary, deterministically. Code that calls `datetime.now()` directly
  forces you to patch: `datetime` is a C type, so you can't set attributes on it; replace the
  module's `datetime` name with a subclass whose `now()` returns a fixed value. That friction is the
  argument for injecting the clock in your own code. (Libraries like freezegun and time-machine
  automate the patching.)
- Count calls when calls matter: "a cache miss makes exactly one request" is behaviour.

## Your task (`exercise.py`)
`impl.py` (read-only) has `RateClient(ttl, clock).get_rate(currency)` and `market_open()`. The
docstrings are the spec. Write at least 6 tests covering:
1. the exact URL requested: default base, base from the env, with and without an API key;
2. that configuration changes are picked up by code that is already imported;
3. caching: reuse before `ttl`, refetch at exactly `ttl`, separate entries per currency, and how
   many network calls each miss makes;
4. a failing network call: the error reaches the caller, and the next call tries again;
5. `market_open` at its opening and closing boundaries and at the weekend, with time frozen.

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived. Real network access is blocked while grading.

## How this connects
- **71-fakes-vs-mocks**: same doubles, but there the seams were constructor parameters. Here you
  create the seams with patching; compare how much easier the injected clock is to test.
- **70-fixtures-tmp-path**: an autouse fixture is the natural home for "clean env, no network".
- **31-ports-and-adapters**: `http_get_json` is an adapter; the more I/O sits behind one function
  like it, the less patching your tests need.
