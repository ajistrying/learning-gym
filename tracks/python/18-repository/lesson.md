# Repository pattern with pluggable storage

**Why this exists.** When business logic is sprinkled with `json.load`, `open()` and SQL, you cannot
test it without real storage, and switching storage means rewriting logic. The repository pattern
puts persistence behind a small, collection-like interface.

**First principles**
- A **repository** looks like an in-memory collection of domain objects: `save`, `get`, `all`,
  `delete`. How it persists (dict, JSON file, database) is hidden.
- The domain/service layer depends on a `Protocol` for the repository, never on a concrete class
  (dependency inversion again). It is "persistence ignorant".
- You then provide several implementations: an **in-memory** one (fast, perfect for tests) and a
  real one (here: a JSON file).
- **Contract tests**: one test suite, parametrized over every implementation, defines the
  behaviour all of them must share. That's how you know the fake is honest.
- Repositories store and retrieve; rules (titles can't be blank, how ids are made) live in the
  service.

**Arjan's angle:** he uses this pattern as the backbone of small apps: dataclass models, a repository
Protocol, an in-memory version for tests and a real one for production, chosen in `main`.

## Your task (`exercise.py`)
1. `Task`: frozen dataclass `id: str`, `title: str`, `done: bool = False` (given).
2. `TaskRepository(Protocol)`: `save(task) -> None` (insert or replace by id), `get(task_id) -> Task`
   (raises `KeyError` if missing), `all() -> list[Task]` (in first-insertion order),
   `delete(task_id) -> None` (raises `KeyError` if missing).
3. `InMemoryTaskRepository()` and `JsonTaskRepository(path)` implementing it. The JSON version stores
   a list of task objects in the file, treats a missing file as empty, and a *new instance* on the
   same path must see earlier data.
4. `TaskService(repo: TaskRepository, new_id: Callable[[], str] = lambda: uuid4().hex)`:
   `create(title) -> Task` (strip title; blank -> `ValueError`), `complete(task_id) -> Task`
   (store and return a done copy), `pending() -> list[Task]`.
