# Writing tests: fakes, spies and mocks

**Why this exists.** Most real code has side effects: it writes to a database, sends mail, calls an
API. You can't unit-test that against the real things (slow, flaky, sends real mail), so you hand the
code **test doubles**. Interviewers love "how would you test this service?", and the strong answer is
not "mock everything": it's knowing *which* double to use and *what* to assert.

**First principles**
- **Inject dependencies through interfaces.** `SignupService` receives a `UserRepo` and a `Mailer` in
  its constructor. Production passes a Postgres repo and an SMTP mailer; tests pass doubles. No module
  mocking, no monkey-patching imports.
- **Fake**: a working, simplified implementation (a `Map` instead of a database). Use it for
  dependencies with *state* your code reads back. Then assert on the **state** afterwards: "the repo
  now holds this user". The test doesn't care whether the code called `save` once or upserted.
- **Spy / mock**: records calls. `const send = mock.fn<Mailer["send"]>()` gives a typed function
  with `send.mock.callCount()` and `send.mock.calls[i].arguments`. `mock.method(obj, "save", impl)`
  replaces a method on a real object (handy to make one call throw); `mock.restoreAll()` undoes it.
- **Assert interactions only where the interaction IS the behaviour.** A welcome mail leaving the
  system is an observable outcome: check it was sent *once* with the *exact* message. A call to
  `repo.save` is an implementation detail: check the repo's contents instead. Over-asserting calls
  makes tests break on every refactor while catching no extra bugs.
- **Order of effects matters when a failure is possible.** "Save, then notify" means a failed save
  must not send a mail. You test it by making the save fail and checking nothing was sent.
- Use `beforeEach` to build fresh doubles per test, so one test's calls never leak into another's.

## Your task (`exercise.ts`)
`impl.ts` (read-only) has `SignupService.signup(email, name)`; its doc comment is the spec. A fake
`InMemoryUsers` is started for you. Write at least 4 tests covering:
1. what gets stored and returned (including email normalization);
2. the welcome mail: that it's sent, how many times, to whom, and with what content;
3. signing up an email that's already taken (written differently): the error, and that nothing
   was stored or sent;
4. what happens to the mail when saving fails.

`gym check` runs your tests against `impl.ts` (must pass) and against several buggy variants (each
must make at least one of your tests fail), and names the rough area of any that survived.

## How this connects
- **python/71-fakes-vs-mocks** is the Python twin: `mock.fn` plays the role of `Mock()`,
  `callCount` of `call_count`, `mock.method` of `patch.object`. Python 69-70 cover the basics and
  fixtures that TS 48 covers; python/72 the error cases.
- **TS 31 (rescue an untestable module)** is the reverse move: pulling hidden dependencies out into
  injected interfaces so a test like this one becomes possible.
- **TS 50** adds the double you'll need most often after these: a fake clock.
