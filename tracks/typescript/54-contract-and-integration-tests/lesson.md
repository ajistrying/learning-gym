# Contract and integration tests

Real services sit on ports: a `NoteRepo` interface with a fast in-memory implementation for tests
and a real one (here a JSON file) for production. Two questions follow:

1. **Does each implementation do what the interface promises?**
2. **Can I test the code above the port (the handler) quickly, without the real store?**

## Contract tests

Write the interface's promises down *once*, as a function that registers tests for any
implementation, and call it once per implementation:

```ts
type Fixture = { repo: NoteRepo; cleanup?: () => Promise<void> }

function repoContract(name: string, makeRepo: () => Promise<Fixture>) {
  describe(`${name} honours the NoteRepo contract`, () => {
    let fx: Fixture
    beforeEach(async () => { fx = await makeRepo() })   // a fresh, empty store per test
    afterEach(async () => { await fx.cleanup?.() })
    test("get returns undefined for an unknown id", async () => { /* only NoteRepo methods */ })
  })
}

repoContract("InMemoryNoteRepo", async () => ({ repo: new InMemoryNoteRepo() }))
repoContract("JsonFileNoteRepo", async () => { /* mkdtemp, new JsonFileNoteRepo(path), cleanup = rm */ })
```

The factory plus `beforeEach`/`afterEach` is node:test's version of a pytest fixture: each test gets
an isolated store and nothing leaks between tests. For the file store that means a fresh temp
directory (`mkdtemp(join(tmpdir(), "notes-"))`), removed afterwards.

Running the file store's tests against a real file system makes them **integration tests**: they
catch serialization, persistence and "reopen the file" bugs that no mock would.

## Verified fakes

Once `InMemoryNoteRepo` passes the same contract as the file store, it's a **verified fake**: safe
to use in handler tests, because wherever the handler can tell, it behaves like the real thing.
Handler tests then check only the handler's job: routing, validation, status codes.

## Your task

Write tests in `exercise.ts` for `impl.ts` (read its doc comments) that pass on it and fail on each
planted bug. Bugs are planted in one repo implementation or in the handler. You need:

- **One** contract suite, run against both repos, covering every promise in the `NoteRepo` comment:
  create/get, unknown ids for get/update/remove, creation order (with more than a handful of notes),
  unique ids even after a removal, update merging and sticking, remove once, and copies.
- A file-store-only test: a second instance on the same path.
- Handler tests over an in-memory repo: create and fetch, POST validation (including blank
  titles), unknown ids for GET and DELETE, DELETE twice, wrong method and unknown path.

At least 10 tests (a contract test counts once in the source, even though it runs twice).

## How this connects

- Python 78 builds the same contract suite with pytest fixtures (`@pytest.fixture(params=[...])`
  and `tmp_path`); here the factory function and `beforeEach` play those roles.
- Exercise 18 (inventory repository) defined a repository port; this is how you'd test any adapter
  you write for it.
- Exercise 53 warned against mocks for queries; a verified fake is the alternative.
